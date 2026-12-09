set term lua tikz standalone color size 8in,3in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/69-multi-coupled-learning.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set style fill solid .75 border -1
set boxwidth .32
set multiplot layout 1,2
set title '(a) Reporting gains'
set xrange [-.5:3.5]
set xtics ('Equal' 0,'Naive' 1,'IPW' 2,'IPW0' 3)
set yrange [0:155]
set ylabel 'Gain (USD/fleet-window)'
set key top right
plot datafile using ($1-.17):2 with boxes lc rgb '#0072B2' title 'Raw incremental', \
     '' using ($1+.17):3 with boxes lc rgb '#E69F00' title 'Unrecovered'
set title '(b) Greedy policy'
set yrange [0:.7]
set ylabel 'Violation fraction'
set boxwidth .6
unset key
plot datafile using 1:4 with boxes lc rgb '#0072B2'
unset multiplot
