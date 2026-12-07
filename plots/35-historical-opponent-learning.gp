set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/35-historical-opponent-learning.dat"
set xlabel 'Operating day index'
set ylabel 'Focal net change (USD/day)'
set key top right opaque box font ',7' samplen 1
set grid ytics
plot datafile using 1:2 with linespoints pt 7 ps .35 lw 1.2 lc rgb '#0072B2' title 'Update minus frozen', \
     0 with lines dt 3 lc rgb '#777777' notitle
