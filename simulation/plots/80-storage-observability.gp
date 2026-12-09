set term lua tikz standalone color size 7in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/80-storage-observability.dat"
set datafile commentschars "#"
set border 3
set tics nomirror out
set grid ytics
set xrange [-.5:10.5]
set xtics (0,5,10)
set xlabel 'Component-report deviation (MW)'
set ylabel 'Rejection probability'
set yrange [0:1.08]
set key top left
plot datafile every 4::0 using 1:4 with linespoints lc rgb '#666666' pt 6 title 'Aggregate (also +terminal SOC)', \
     datafile every 4::2 using 1:4 with linespoints lc rgb '#0072B2' pt 7 title '+SOC trajectory', \
     datafile every 4::3 using 1:4 with linespoints lc rgb '#E69F00' pt 5 title 'Separate components', \
     datafile every 4::2 using 1:5 with points lc rgb '#0072B2' pt 6 notitle, \
     datafile every 4::3 using 1:5 with points lc rgb '#E69F00' pt 4 notitle
