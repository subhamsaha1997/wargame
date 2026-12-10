set term lua tikz standalone color size 8in,3.2in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = 'results/learning-followup/96-fleet-learning-population.dat'
set datafile commentschars '#'
set grid ytics lc rgb '#dddddd'
set key font ',8' samplen 1
set xlabel 'Number of designated learning owners'
set xtics (1,3,5,7,10)
set style line 1 lc rgb '#0072B2' lw 1.5 pt 7
set style line 2 lc rgb '#E69F00' lw 1.5 pt 5
set style line 3 lc rgb '#009E73' lw 1.5 pt 9
name(i)=i==1?'Truthful rivals':i==2?'Random rivals':'Fixed strategic rivals'
set multiplot layout 1,2
set ylabel 'Focal settlement (USD/window)'
set yrange [150:420]
set key top right
plot for [i=1:3] datafile index i using 5:9 with linespoints ls i title name(i), \
     for [i=1:3] datafile index (i+3) using 5:9 with linespoints ls i dt 2 pt 6 notitle
set ylabel 'Fleet settlement (USD/window)'
set yrange [2800:4600]
unset key
plot for [i=1:3] datafile index i using 5:10 with linespoints ls i notitle, \
     for [i=1:3] datafile index (i+3) using 5:10 with linespoints ls i dt 2 pt 6 notitle
unset multiplot
