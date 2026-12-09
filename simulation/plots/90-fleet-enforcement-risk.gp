set term lua tikz standalone color size 8in,3.2in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/learning-extension/90-fleet-enforcement-risk.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8'
set multiplot layout 1,2
set xlabel 'Surveillance window'
set ylabel 'Violation rate (\%)'
set yrange [0:100]
plot datafile index 0 using 2:($3*100) with lines lw 1.5 lc rgb '#777777' title 'Known risk', \
     datafile index 1 using 2:($3*100) with lines lw 1.5 lc rgb '#0072B2' title 'Exponential estimate', \
     datafile index 2 using 2:($3*100) with lines lw 1.5 lc rgb '#E69F00' title 'Empirical estimate', \
     datafile index 3 using 2:($3*100) with lines lw 1.5 lc rgb '#009E73' title 'Beta--Bernoulli estimate', \
     datafile index 4 using 2:($3*100) with lines lw 1.5 lc rgb '#CC79A7' title 'Pooled estimate'
set yrange [0:20]
set ylabel 'Estimated audit risk (\%)'
plot datafile index 1 using 2:($5*100) with lines lw 1.5 lc rgb '#0072B2' title 'Selected', \
     datafile index 1 using 2:($6*100) with lines lw 1.5 lc rgb '#E69F00' title 'Not selected', \
     10 with lines dt 2 lc rgb '#777777' title 'Actual'
unset multiplot
