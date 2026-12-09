set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/18-award-stage.dat"
set xlabel 'Deficiency charge (per MW)'
set ylabel 'Unavailable reserve (MW)'
set yrange [0:5.5]
set key top right opaque box font ',7' samplen 1
set grid ytics
plot datafile using 1:3 with linespoints pt 7 ps .3 lw 1.5 lc rgb '#0072B2' title 'Flexible award', \
     '' using 1:5 with linespoints pt 5 ps .3 lw 1.5 lc rgb '#D55E00' title 'Binding 4 MW award'
