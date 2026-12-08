set term lua tikz standalone color size 8in,3in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/64-multi-stage-games.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set style fill solid .75 border -1
set boxwidth .32
set multiplot layout 1,2
set title '(a) Update dynamics'
set xrange [-.5:1.5]
set xtics ('Simultaneous' 0,'Sequential' 1)
set ylabel 'Initial profiles'
set yrange [0:55]
set key top left
plot datafile index 0 using ($1-.17):2 with boxes lc rgb '#0072B2' title 'Fixed point', \
     '' index 0 using ($1+.17):3 with boxes lc rgb '#E69F00' title 'Two-cycle'
set title '(b) Best response'
set xrange [9:41]
set xtics 10,10,40
set yrange [0:25]
set xlabel 'Rival report (MW)'
set ylabel 'Best response (MW)'
unset key
plot datafile index 1 using 1:2 with linespoints pt 7 lw 1.5 lc rgb '#0072B2'
unset multiplot
