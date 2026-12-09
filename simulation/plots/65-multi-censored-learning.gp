set term lua tikz standalone color size 5.5in,3in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/65-multi-censored-learning.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set style fill solid .75 border -1
set boxwidth .32
set xlabel 'Exploration probability'
set xrange [-.01:.11]
set xtics (0,.02,.10)
set yrange [0:450]
set ylabel 'Expected regret (USD/round)'
set key top right
plot datafile using 1:2 with linespoints pt 7 lw 1.5 lc rgb '#0072B2' title 'During learning', \
     '' using 1:3 with linespoints pt 5 lw 1.5 lc rgb '#E69F00' title 'Final greedy policy'
