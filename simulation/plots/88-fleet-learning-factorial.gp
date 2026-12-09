set term lua tikz standalone color size 8in,3.2in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/88-fleet-learning-factorial.dat"
set datafile commentschars "#"
set grid ytics
set yrange [0:100]
set xlabel 'Surveillance window'
set ylabel 'Violation rate (\%)'
set key font ',8'
set multiplot layout 1,2
set title 'Frozen monitor weights'
plot datafile index 0 using 2:($3*100) with lines lw 1.5 lc rgb '#777777' title 'Frozen estimates', \
     datafile index 4 using 2:($3*100) with lines lw 1.5 lc rgb '#E69F00' title 'Rival tracking only', \
     datafile index 2 using 2:($3*100) with lines lw 1.5 lc rgb '#0072B2' title 'Enforcement only', \
     datafile index 6 using 2:($3*100) with lines lw 1.5 lc rgb '#009E73' title 'Joint owner learning'
set title 'Adaptive monitor weights'
plot datafile index 1 using 2:($3*100) with lines lw 1.5 lc rgb '#777777' title 'Frozen estimates', \
     datafile index 5 using 2:($3*100) with lines lw 1.5 lc rgb '#E69F00' title 'Rival tracking only', \
     datafile index 3 using 2:($3*100) with lines lw 1.5 lc rgb '#0072B2' title 'Enforcement only', \
     datafile index 7 using 2:($3*100) with lines lw 1.5 lc rgb '#009E73' title 'Joint owner learning'
unset multiplot
