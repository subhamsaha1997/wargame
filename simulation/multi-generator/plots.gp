# Run from multi_generator/ after node plot-data.cjs.
set terminal pdfcairo enhanced color size 10in,7in font "Sans,10"
set output 'results/multi-generator/synthetic-learning.pdf'
file='results/multi-generator/plot-summary.dat'
set multiplot layout 2,2 rowsfirst
set style fill solid 0.8 border -1
set boxwidth .32
set grid ytics
set key top right
set title '(a) Best-response update dynamics'
set xrange [-.5:1.5]
set xtics ('Simultaneous' 0,'Sequential' 1)
set ylabel 'Number of initial profiles'
set yrange [0:55]
plot file index 0 using ($1-.17):2 with boxes lc rgb '#386cb0' title 'Fixed point', \
     '' index 0 using ($1+.17):3 with boxes lc rgb '#e08214' title 'Two-cycle'
set title '(b) Censored opponent learning'
set xlabel 'Random exploration probability'
set xtics (0,.02,.1)
set xrange [-.01:.11]
set yrange [0:450]
set ylabel 'Expected regret (USD/round)'
plot file index 1 using 1:2 with linespoints pt 7 lc rgb '#386cb0' title 'Training', \
     '' index 1 using 1:3 with linespoints pt 5 lc rgb '#e08214' title 'Final greedy policy'
set title '(c) High profit does not imply equilibrium'
set xlabel ''
set xrange [-.5:4.5]
set xtics ('Memoryless' 0,'Myopic M1' 1,'M1 50k' 2,'M1 200k' 3,'Sample mean' 4) rotate by -25
set yrange [0:1.1]
set ylabel 'Fraction of runs'
set boxwidth .18
plot file index 2 using ($1-.2):4 with boxes lc rgb '#386cb0' title 'Both above Nash', \
     '' index 2 using 1:5 with boxes lc rgb '#e08214' title 'Above Nash + on-path gap <= 1', \
     '' index 2 using ($1+.2):6 with boxes lc rgb '#1b9e77' title 'Above Nash + all-state gap <= 1'
set title '(d) Monitor coverage ablation'
set xtics ('Both hours' 0,'First hour only' 1) rotate by 0
set xrange [-.5:1.5]
set yrange [0:330]
set ylabel 'Gain (USD/window)'
set boxwidth .32
plot file index 3 using ($1-.17):2 with boxes lc rgb '#386cb0' title 'Raw incremental gain', \
     '' index 3 using ($1+.17):3 with boxes lc rgb '#e08214' title 'Unrecovered before fines'
unset multiplot
unset output
