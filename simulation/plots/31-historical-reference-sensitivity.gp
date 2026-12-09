set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/31-historical-reference-sensitivity.dat"
set xlabel 'Reference noise SD (MWh)'
set ylabel 'Alarm probability'
set yrange [0:1]
set key center right opaque box font ',7' samplen 1
set grid ytics
plot datafile using 1:4 with lines lw 1.5 lc rgb '#0072B2' title 'Shortfall: analytical', \
     '' using 1:3 with points pt 7 ps .55 lc rgb '#0072B2' title 'Shortfall: simulated', \
     '' using 1:5 with linespoints pt 5 ps .4 lw 1.3 lc rgb '#D55E00' title 'No shortfall: simulated'
