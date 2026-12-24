#!/bin/bash
# view.sh board.kicad_pcb out.png layers [dpi] [x y w h (board mm)]  -> PNG of the board area
R="$(cd "$(dirname "$0")/../.." && pwd)"; b="$1"; o="$2"; l="${3:-F.Cu,F.Mask,F.Courtyard,F.Fab,F.Silkscreen,Edge.Cuts}"; d="${4:-200}"
t="$R/work/view_$$"; mkdir -p "$t"
kicad-cli pcb export pdf --mode-single --include-border-title=false --layers "$l" -o "$t/v.pdf" "$b" >/dev/null 2>"$t/err" || kicad-cli pcb export pdf --layers "$l" -o "$t/v.pdf" "$b" >>"$t/err" 2>&1
s=$(python3 -c "print($d/25.4)")
if [ -n "$5" ]; then x=$5;y=$6;w=$7;h=$8; else x=-3;y=-3;w=106;h=86; fi
read X Y W H <<<$(python3 -c "s=$s;print(round((50+$x)*s),round((50+$y)*s),round($w*s),round($h*s))")
pdftoppm -r $d -x $X -y $Y -W $W -H $H -png -singlefile "$t/v.pdf" "${o%.png}" 2>/dev/null || cat "$t/err"; rm -rf "$t"
