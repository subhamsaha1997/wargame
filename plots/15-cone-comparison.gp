set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/15-cone-comparison.dat"
stats datafile using 15 nooutput
aligned_frontier = STATS_mean
stats datafile using 16 nooutput
cone_frontier = STATS_mean
set xlabel 'Modeled gain'
set ylabel 'Alarm probability'
set xrange [0:3]
set yrange [0:1]
set key bottom right opaque box font ',7' samplen 1
set grid ytics
set arrow 1 from cone_frontier,0 to cone_frontier,0.8 nohead dt 2 lc rgb '#D55E00'
set arrow 2 from aligned_frontier,0 to aligned_frontier,0.8 nohead dt 2 lc rgb '#0072B2'
plot datafile using 1:4 with lines lw 1.5 lc rgb '#0072B2' title 'Gain aligned', \
     '' every 5 using 1:2:3 with yerrorbars pt 7 ps .35 lc rgb '#0072B2' title 'Gain aligned MC', \
     '' using 1:7 with lines lw 1.5 lc rgb '#D55E00' title 'Cone aligned', \
     '' every 5 using 1:5:6 with yerrorbars pt 5 ps .35 lc rgb '#D55E00' title 'Cone aligned MC', \
     0.8 with lines dt 3 lc rgb '#555555' title 'Target'
