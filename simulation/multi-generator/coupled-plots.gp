# Run from multi_generator/ after coupled-plot-data.cjs.
set terminal pdfcairo enhanced color size 10in,7in font "Sans,10"
set output 'results/multi-generator/coupled-learning.pdf'
file='results/multi-generator/coupled-plot.dat'
set multiplot layout 2,2 rowsfirst
set style fill solid .85 border -1
set grid ytics
set key top right font ',8'
set boxwidth .35
set title '(a) Audit selection bias: fixed population'
set ylabel 'Estimated gain slope (USD/MW)'
set xrange [-.5:3.5]
set yrange [0:16]
set xtics ('Population' 0,'Naive' 1,'IPW' 2,'HT' 3)
plot file index 2 using ($1-.18):2 with boxes lc rgb '#386cb0' title 'Hour 1', \
     '' index 2 using ($1+.18):3 with boxes lc rgb '#e08214' title 'Hour 2'
set title '(b) Moderate fine (250 USD)'
set xrange [-.5:5.5]
set yrange [0:155]
set xtics ('Equal' 0,'Naive' 2,'IPW' 4)
set ylabel 'Gain (USD/fleet-window)'
set boxwidth .65
plot file index 0 using (($1==0||$1==2||$1==4)?$1-.33:1/0):2 with boxes lc rgb '#386cb0' title 'Raw incremental', \
     '' index 0 using (($1==0||$1==2||$1==4)?$1+.33:1/0):3 with boxes lc rgb '#e08214' title 'Unrecovered'
set title '(c) Fine certificate vs weight constraint'
set xrange [.14:.56]
set yrange [0:1250]
set xtics (.2,.36,.5)
set xlabel 'Minimum allowed weight'
set ylabel 'Uniform fixed fine (USD)'
plot file index 1 using 1:2 with linespoints pt 7 lw 2 lc rgb '#386cb0' title 'Finite-domain certificate', \
     600 with lines dt 2 lc rgb '#e08214' title 'Fine = 600'
set title '(d) Greedy truthfulness at fine 600 USD'
set xlabel ''
set ylabel 'Final truthful runs (%)'
set xrange [-.5:3.5]
set yrange [0:110]
set xtics ('Equal' 0,'Naive' 1,'IPW' 2,'Guard' 3)
set boxwidth .6
unset key
plot file index 0 using ($1==1?0:$1==3?1:$1==5?2:$1==8?3:1/0):6 with boxes lc rgb '#386cb0'
unset multiplot
unset output
