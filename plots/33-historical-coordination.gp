set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/33-historical-coordination.dat"
set xlabel 'Operating day index'
set ylabel 'Operating margin difference (USD/day)'
set key top right opaque box font ',7' samplen 1
set grid ytics
plot datafile using 1:4 with lines lw 1.3 lc rgb '#0072B2' title 'Central minus decentralized', \
     0 with lines dt 3 lc rgb '#777777' notitle
