set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/23-closest-means.dat"
set xlabel 'Excess gain threshold'
set ylabel 'Minimum alarm probability'
set yrange [0:1]
set key top left opaque box font ',7' samplen 1
set grid ytics
plot datafile using 1:9 with linespoints pt 7 ps .5 lw 1.5 lc rgb '#0072B2' title 'Convex mean sets'
