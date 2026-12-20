#!/usr/bin/env python3
"""Check the OSD's Memory option against the RAM size the core takes from it.

    python verilator\\run_ram.py [--sv FILE]

MacPPC7300.sv is the MiSTer's top level and does not go through Verilator, so
the RAM size's own lines (from ram_opt's declaration to its register) are
taken out of it into a module, as they stand. All 8 values of status[7:5] run
against all 4 of sdram_mod. The sizes expected are the labels in CONF_STR, so
the list and the decode cannot drift apart: the size named, cut to 28, 28, 60
or 124 MB (sdram_mod 0 to 3), and 28 MB for a value with no label.

Also checked: one Memory line, with no hide flag (Main's MGL options skip a
name found twice, hidden or not); its order, which saved settings rely on; and
syn/mister.py's copy of the positions (its cfg --ram) and of the .cfg's name.

Runs from Windows (through WSL) or directly under Linux. A few seconds.
"""

import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SV = os.path.join("..", "MacPPC7300.sv")
ORDER = [28, 60, 124, 16]          # 28, 60, 124 as on the 128 MB boards since 2026-10-21
LARGEST = [28, 28, 60, 124]        # by sdram_mod: unknown, 32, 64, 128 MB

TB = """module ram_dut(input wire clk_mem, input wire [1:0] sdram_mod, input wire [127:0] status,
	output wire [7:0] q);
%s
assign q = ram_opt;
endmodule

module ram_tb;
reg clk = 0;
reg [1:0] mod;
reg [127:0] status;
wire [7:0] q;
ram_dut dut(.clk_mem(clk), .sdram_mod(mod), .status(status), .q(q));
initial begin
	for (int m = 0; m < 4; m++) for (int v = 0; v < 8; v++) for (int f = 0; f < 2; f++) begin
		mod = m[1:0];
		status = {128{f[0]}};           // the other options' bits must not matter
		status[7:5] = v[2:0];
		#1 clk = 1; #1 clk = 0; #1;
		$display("RAM %%0d %%0d %%0d", m, v, q);
	end
	$finish;
end
endmodule
"""


def main():
    if os.name == "nt":
        return subprocess.call(["wsl", "--cd", HERE, "--", "python3", "run_ram.py"] + sys.argv[1:])

    a = sys.argv[1:]
    with open(a[a.index("--sv") + 1] if "--sv" in a else os.path.join(HERE, SV)) as fh:
        text = fh.read()
    bad = 0

    lines = re.findall(r'^\s*"([^"]*),Memory,([^";]*);"', text, re.M)
    if len(lines) != 1 or lines[0][0] != "O[7:5]":
        print("FAIL: CONF_STR wants one Memory line, O[7:5]; it has %s" % [l[0] for l in lines])
        return 1
    sizes = [int(s[:-2]) for s in lines[0][1].split(",")]
    if sizes != ORDER:
        print("FAIL: the list is %s; saved settings need %s" % (sizes, ORDER))
        bad += 1

    # the board tool writes the position into a .cfg itself
    with open(os.path.join(HERE, "..", "syn", "mister.py")) as fh:
        tool = re.search(r"^RAM_OPTION = \{([^}]*)\}", fh.read(), re.M)
    tool = {int(k): int(v) for k, v in re.findall(r"(\d+): (\d+)", tool.group(1))} if tool else None
    if tool != {mb: i for i, mb in enumerate(sizes)}:
        print("FAIL: syn/mister.py's RAM_OPTION is %s, not the list's positions" % tool)
        bad += 1

    ver = re.search(r'^\s*"v,(\d+);"', text, re.M)
    with open(os.path.join(HERE, "..", "syn", "mister.py")) as fh:
        if not ver or "MacPPC7300_v%s.CFG" % ver.group(1) not in fh.read():
            print("FAIL: syn/mister.py does not write the .cfg of CONF_STR's version")
            bad += 1

    m = re.search(r"^reg\s+\[7:0\] ram_opt;.*?^always @\(posedge clk_mem\) ram_opt <=[^\n]*", text, re.M | re.S)
    if not m:
        print("FAIL: the RAM size's lines are not where this script looks in MacPPC7300.sv")
        return 1

    cache = os.path.join(os.path.expanduser("~"), ".cache", "macppc7300")
    build = os.path.join(os.environ.get("MACPPC7300_BUILD") or os.path.join(cache, "verilator"), "ram")
    os.makedirs(build, exist_ok=True)
    tb = os.path.join(build, "ram_tb.sv")
    with open(tb, "w") as fh:
        fh.write(TB % m.group(0))
    r = subprocess.run(["verilator", "--binary", "--timing", "-j", "0", "-Wno-fatal", "--top-module", "ram_tb",
                        "-Mdir", build, "-o", "ram_tb", tb],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if r.returncode:
        print(r.stdout)
        print("building the RAM size's bench failed")
        return 1
    out = subprocess.run([os.path.join(build, "ram_tb")], stdout=subprocess.PIPE, text=True).stdout
    got = {}
    for mod, v, q in re.findall(r"^RAM (\d) (\d) (\d+)", out, re.M):
        got.setdefault((int(mod), int(v)), set()).add(int(q))

    print("status[7:5]    " + "".join("%5d" % v for v in range(8)))
    for mod in range(4):
        row = ""
        for v in range(8):
            want = min(sizes[v] if v < len(sizes) else 28, LARGEST[mod])
            q = got.get((mod, v), set())
            ok = q == {want}
            bad += not ok
            row += "%5s" % "/".join(str(x) for x in sorted(q)) + ("" if ok else "(want %d)" % want)
        print("sdram_mod %d    %s" % (mod, row))
    print("FAIL: %d wrong" % bad if bad else "ok: 32 combinations, every size the one the OSD names, cut to the board's")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
