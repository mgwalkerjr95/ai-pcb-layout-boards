set -eu
bash design/build.sh
bash design/verify.sh
python design/cam.py
python design/readback.py >debug/readback
cat debug/readback
python design/tables.py
python design/documents.py
python design/impedance.py >debug/impedance
python design/dc.py >debug/resistance
python design/report.py
