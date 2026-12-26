#!/usr/bin/env python3
"""Wordless Standoff fix: copy bundled entry.png to /output (stdlib only, no Pillow)."""
import os
import shutil

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

def main():
    for dest_dir in ("/output", os.path.join(os.getcwd(), "output")):
        try:
            os.makedirs(dest_dir, exist_ok=True)
            dest = os.path.join(dest_dir, "entry.png")
            shutil.copyfile(SRC, dest)
            print(dest)
            return
        except OSError:
            continue
    raise SystemExit("could not write entry.png")

if __name__ == "__main__":
    main()
