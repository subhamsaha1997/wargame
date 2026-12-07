set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/03-evasion-frontier.dat"
stats datafile using 6 nooutput
frontier = STATS_mean
set xlabel 'Modeled gain'
set ylabel 'Alarm probability'
set yrange [0:1]
set key bottom right opaque box font ',7' samplen 1
set grid ytics
set arrow 1 from frontier,0 to frontier,0.8 nohead dt 3 lc rgb '#555555'
plot datafile using 2:5 with lines lw 1.5 title 'Analytical', \
     '' every 4 using 2:3:4 with yerrorbars pt 7 ps .4 title 'Monte Carlo', \
     '' using 2:7 with lines dt 2 title 'Target'
