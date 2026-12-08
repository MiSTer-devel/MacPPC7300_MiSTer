#!/usr/bin/env python3
"""Extract Cuda's firmware from rtl/machine/MacPPC7300_cudarom.sv as a binary.

    python verilator\\cudarom.py OUT.bin

The module is the repository's one copy of the firmware: Cuda 2.40, Apple
part 341S0060, 4352 bytes at 0F00-1FFF of the 68HC05's space, as MAME's
"cuda" set has it (CRC32 0F5E7B4A, SHA-1
972b3778146d9787b18c3a9874d505cf606b3e15). MacPPC7300_cuda reads it one byte
a clock, registered, from an array an initial block fills. Quartus makes that
a block RAM ROM (a case statement, the boot ROM's pattern, became 4,372 ALUTs
of logic), and needs no file path at build time, nor does Verilator.

The binary is for what wants a file: MAME's 6805 in Cuda's bench (run_cuda.py
extracts it itself) and hc05dis.py. It is checked against the CRC first, so a
damaged module is found here.
"""

import os
import re
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
SV = os.path.join(HERE, "..", "rtl", "machine", "MacPPC7300_cudarom.sv")
BASE = 0x0F00
SIZE = 0x1100
CRC = 0x0F5E7B4A


def firmware():
    """The firmware's bytes, from the module; ValueError if they are not Cuda 2.40."""
    with open(SV) as f:
        found = re.findall(r"^\s*fw\[(\d+)\]\s*=\s*8'h([0-9A-Fa-f]{2});", f.read(), re.M)
    rom = bytes(int(b, 16) for _, b in found)
    if [int(i) for i, _ in found] != list(range(SIZE)) or zlib.crc32(rom) != CRC:
        raise ValueError("%s is not Cuda 2.40 (341S0060): %d bytes, CRC %08X" % (SV, len(rom), zlib.crc32(rom)))
    return rom


def extract(path):
    rom = firmware()
    with open(path, "wb") as f:
        f.write(rom)
    return rom


def main():
    if len(sys.argv) != 2:
        print("usage: cudarom.py OUT.bin")
        return 2
    try:
        rom = extract(sys.argv[1])
    except ValueError as e:
        print(e)
        return 1
    print("wrote %s: %d bytes at %04X-%04X" % (sys.argv[1], len(rom), BASE, BASE + len(rom) - 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
