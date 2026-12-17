#!/bin/sh
cd "$(dirname "$0")"
python3 port.py v0_1 v0_2 v0_3 v0_4 v0_5 && python3 port_bait.py
