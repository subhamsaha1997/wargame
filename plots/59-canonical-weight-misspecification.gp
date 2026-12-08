set term lua tikz standalone color size 5.5in,3.2in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/59-canonical-weight-misspecification.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set logscale x
set xlabel 'Reference SD (MW)'
set ylabel 'True-gain evasion value'
set key top left
plot datafile using 1:2 with linespoints pt 7 lw 1.5 title 'Calibrated', \
     '' using 1:3 with linespoints pt 5 lw 1.5 title 'Conservative', \
     '' using 1:4 with linespoints pt 9 lw 1.5 title 'Missed interval', \
     '' using 1:7 with lines dt 2 lc rgb '#777777' title 'Irreducible floor'
