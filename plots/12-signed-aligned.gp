set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/12-signed-aligned.dat"
stats datafile using 8 nooutput
frontier = STATS_mean
set xlabel 'Signed modeled gain'
set ylabel 'Alarm probability'
set yrange [0:1]
set key bottom right opaque box font ',7' samplen 1
set grid ytics
set arrow 1 from frontier,0 to frontier,0.8 nohead dt 3 lc rgb '#555555'
plot datafile using 4:7 with lines lw 1.5 title 'Signed test', \
     '' every 4 using 4:5:6 with yerrorbars pt 7 ps .4 title 'Monte Carlo', \
     0.8 with lines dt 2 title 'Target'
