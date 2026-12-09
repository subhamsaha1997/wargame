set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/29-historical-reserve-economics.dat"
set xlabel 'Operating day index'
set ylabel 'Net settlement change (USD/day)'
set key top right opaque box font ',7' samplen 1
set grid ytics
plot datafile using 1:2 with linespoints pt 7 ps .35 lw 1.2 lc rgb '#0072B2' title 'Focal owner', \
     '' using 1:3 with linespoints pt 5 ps .35 lw 1.2 lc rgb '#D55E00' title 'Other owners', \
     '' using 1:4 with lines lw 1.2 lc rgb '#009E73' title 'Fleet', \
     0 with lines dt 3 lc rgb '#777777' notitle
