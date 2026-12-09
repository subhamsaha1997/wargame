set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/24-audit-policy.dat"
set xlabel 'Fixed fine (synthetic units)'
set ylabel 'Expected compliant audit rate'
set yrange [0:1]
set key top right opaque box font ',7' samplen 1
set grid ytics
plot datafile using 1:4 with linespoints pt 7 ps .5 lw 1.5 lc rgb '#0072B2' title 'Conditional policy', \
     '' using 1:5 with linespoints pt 5 ps .5 lw 1.5 lc rgb '#D55E00' title 'Uniform policy', \
     0.05 with lines dt 3 lc rgb '#555555' title '5 percent reference'
