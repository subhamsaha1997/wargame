set term lua tikz standalone color size 8in,3in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/learning-extension/92-fleet-decision-quality.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8'
set xlabel 'Mean CRPS (MW)'
set ylabel 'Greedy stage regret (USD/owner)'
set xrange [0:30]
set multiplot layout 1,2
set title '125 MW, known risk'
set yrange [0:65]
plot datafile index 0 every ::0::0 using 3:4 with points pt 7 ps 1.2 lc rgb '#777777' title 'Frozen beliefs', \
     datafile index 0 every ::1::1 using 3:4 with points pt 5 ps 1.2 lc rgb '#E69F00' title 'Rival tracking', \
     datafile index 0 every ::2::2 using 3:4 with points pt 9 ps 1.2 lc rgb '#0072B2' title 'Empirical prediction', \
     datafile index 0 every ::3::3 using 3:4 with points pt 11 ps 1.2 lc rgb '#009E73' title 'Bayesian prediction'
set title '175 MW, known risk'
set yrange [0:3.2]
plot datafile index 1 every ::0::0 using 3:4 with points pt 7 ps 1.2 lc rgb '#777777' title 'Frozen beliefs', \
     datafile index 1 every ::1::1 using 3:4 with points pt 5 ps 1.2 lc rgb '#E69F00' title 'Rival tracking', \
     datafile index 1 every ::2::2 using 3:4 with points pt 9 ps 1.2 lc rgb '#0072B2' title 'Empirical prediction', \
     datafile index 1 every ::3::3 using 3:4 with points pt 11 ps 1.2 lc rgb '#009E73' title 'Bayesian prediction'
unset multiplot
