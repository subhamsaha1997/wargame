set term lua tikz standalone color size 6.5in,2.7in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/53-tolerance-sensitivity.dat"
set datafile commentschars "#"
set grid ytics
set key font ',7' samplen 1 opaque
set multiplot layout 1,2
set xlabel 'Tolerance'
set ylabel 'Evasion value'
plot datafile using 1:3 with lines lw 1.5 title 'Formula', \
     '' using 1:2 with points pt 7 title 'LP'
set ylabel 'Honest-point alarm rate'
set yrange [0:.055]
plot datafile using 1:4 with linespoints pt 7 title 'Truth', .05 with lines dt 2 title 'Level'
unset multiplot
