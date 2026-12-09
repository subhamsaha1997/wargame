set term lua tikz standalone color size 4.1in,3in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/learning-extension/91-fleet-rival-prediction.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8'
set xlabel 'Censored observations (\%)'
set ylabel 'Mean CRPS (MW)'
set xrange [0:100]
set yrange [0:*]
plot datafile index 0 using ($3*100):4 with linespoints lw 1.5 pt 7 lc rgb '#777777' title 'Rival tracking', \
     datafile index 1 using ($3*100):4 with linespoints lw 1.5 pt 5 lc rgb '#0072B2' title 'Empirical prediction', \
     datafile index 2 using ($3*100):4 with linespoints lw 1.5 pt 9 lc rgb '#009E73' title 'Bayesian prediction'
