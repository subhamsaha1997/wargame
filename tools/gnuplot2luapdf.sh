#!/bin/sh
# Called in the Makefile's isolated work directory; stdout is TeX.
set -eu
test "$#" -eq 2
plot=$1
output=$2
: "${DATAFILE:?DATAFILE must name an existing simulation dataset}"
test -f "$DATAFILE"
# Use a locally installed style if the distro stores it outside the TeX tree.
if ! kpsewhich gnuplot-lua-tikz.sty >/dev/null; then
    style=$(find /usr/share -name gnuplot-lua-tikz.sty -print -quit)
    if [ -n "$style" ]; then
        TEXINPUTS="$(dirname "$style")//:${TEXINPUTS-}"
        export TEXINPUTS
    else
        gnuplot -e 'set terminal lua tikz createstyle'
        test -f gnuplot-lua-tikz.sty
    fi
fi
gnuplot "$plot" > plot.tex
test -s plot.tex
if ! lualatex -halt-on-error -interaction=nonstopmode plot.tex > plot-build.log 2>&1; then
    cat plot-build.log >&2
    exit 1
fi
test -s plot.pdf
mv plot.pdf "$output"
