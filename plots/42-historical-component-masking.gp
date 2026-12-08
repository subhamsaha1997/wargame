set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/42-historical-component-masking.dat"
set xlabel 'Aggregate-null deviation $\delta$ (MW)'
set ylabel 'Rejection probability $\beta(\delta)$'
set yrange [0:1]
set key top left opaque box font ',7' samplen 1
set grid ytics
plot datafile using 1:6 with lines dt 2 lw 1.3 lc rgb '#555555' title 'Aggregate analytical', \
     '' using 1:4 with points pt 7 ps .5 lc rgb '#555555' title 'Aggregate simulated', \
     '' using 1:7 with lines lw 1.3 lc rgb '#0072B2' title 'Component analytical', \
     '' using 1:5 with points pt 5 ps .5 lc rgb '#0072B2' title 'Component simulated'
