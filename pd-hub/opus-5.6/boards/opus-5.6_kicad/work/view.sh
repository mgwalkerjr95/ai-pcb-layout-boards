#!/bin/zsh
# view.sh sheet.kicad_sch out  -> ../ref/out.png
cd ./work
kicad-cli sch export pdf -o $TMPDIR/$2.pdf --exclude-drawing-sheet ../hub/$1 >/dev/null 2>&1 || kicad-cli sch export pdf -o $TMPDIR/$2.pdf ../hub/$1
pdftoppm -r ${3:-110} -png -singlefile $TMPDIR/$2.pdf ../ref/$2
