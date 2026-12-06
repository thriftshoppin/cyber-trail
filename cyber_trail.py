#!/usr/bin/env python3
"""Compatibility shim: the travel game now lives in cybercode.trail."""
import sys
from cybercode.trail import main

if __name__ == "__main__":
    main("--ai-dm" in sys.argv or "-ai" in sys.argv)
