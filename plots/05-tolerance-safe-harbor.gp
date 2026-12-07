set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/05-tolerance-safe-harbor.dat"
set xlabel 'Deviation per interval'
set ylabel 'Alarm probability'
set yrange [0:1]
set key bottom right opaque box font ',7' samplen 1
set grid ytics
plot datafile using 1:4 with lines lw 1.5 title 'Equivalent screens', \
     '' every 4 using 1:2:3 with yerrorbars pt 7 ps .4 title 'Monte Carlo', \
     '' using 1:5 with lines dt 2 title 'Honest alarm rate'
