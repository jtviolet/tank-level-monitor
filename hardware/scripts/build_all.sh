#!/bin/bash
# Regenerates everything from design.py: board, routing, pours, schematic, checks, fab outputs.
set -e
cd /home/claude/tools
/usr/bin/python3 do_route.py | grep -E "FAIL|hidden|round|stitch|signals"
/usr/bin/python3 gen_sch.py
(cd /home/claude/proj && kicad-cli sch export netlist --format kicadsexpr -o /tmp/sch.net tank_level_monitor.kicad_sch >/dev/null)
/usr/bin/python3 drc.py | tail -2
/usr/bin/python3 check_net.py
/usr/bin/python3 export.py | grep -E "step|ERR|gerber"
