set term lua tikz standalone color size 8in,3in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/70-multi-safe-screen.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set style fill solid .75 border -1
set boxwidth .32
set multiplot layout 1,2
set title '(a) Uniform fine requirement'
set xrange [.16:.54]
set xtics (.2,.36,.5)
set yrange [0:1250]
set ylabel 'Fixed fine (USD)'
set xlabel 'Minimum allowed weight'
set key top right
plot datafile index 1 using 1:2 with linespoints pt 7 lw 1.5 lc rgb '#0072B2' title 'Exact at sampled weights', \
     600 with lines dt 2 lc rgb '#E69F00' title 'Fine = 600'
set title '(b) Final greedy truthfulness'
set xlabel ''
set xrange [-.5:5.5]
set xtics ('E600' 0,'N600' 1,'I600' 2,'I1400' 3,'G600' 4,'G0' 5) rotate by -25
set yrange [0:1.08]
set ylabel 'Fraction of runs'
set boxwidth .6
unset key
plot datafile index 0 using 1:6 with boxes lc rgb '#0072B2'
unset multiplot
