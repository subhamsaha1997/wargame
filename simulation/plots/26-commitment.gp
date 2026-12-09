set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/26-commitment.dat"
set xlabel 'Audit probability after alarm'
set ylabel 'Violation utility (synthetic units)'
set xrange [0:1]
set key top right opaque box font ',7' samplen 1
set grid ytics
plot datafile using 1:3 with lines lw 1.5 lc rgb '#0072B2' title 'Violation utility', \
     0 with lines dt 2 lc rgb '#555555' title 'Compliance payoff'
