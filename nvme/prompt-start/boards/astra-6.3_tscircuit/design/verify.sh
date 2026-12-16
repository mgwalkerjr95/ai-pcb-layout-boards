set -e
python design/link.py
node design/drc.mjs
tsci check shorts output/adapter.circuit.json >debug/shorts 2>debug/shorts.log
tsci check pcb-style output/adapter.circuit.json >debug/style 2>debug/style.log
cat debug/shorts debug/style
