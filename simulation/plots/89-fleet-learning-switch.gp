set term lua tikz standalone color size 8in,3.2in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/89-fleet-learning-switch.dat"
set datafile commentschars "#"
set grid ytics
# Determine the horizon before setting the violation-rate plotting range.
stats datafile index 0 using 2 nooutput
H=STATS_max
set xrange [0:H]
set yrange [0:100]
set xlabel 'Surveillance window'
set ylabel 'Violation rate (\%)'
set key font ',8'
set multiplot layout 1,2
set arrow from H/2,0 to H/2,100 nohead dt 2 lc rgb '#777777'
set title 'Rival tracking only'
plot datafile index 4 using (floor(($2-1)/10)*10+5.5):($3*100) smooth unique with lines lw 1.5 lc rgb '#777777' title 'Frozen weights', \
     datafile index 5 using (floor(($2-1)/10)*10+5.5):($3*100) smooth unique with lines lw 1.5 lc rgb '#E69F00' title 'Activate weight learning'
set title 'Joint owner learning'
plot datafile index 6 using (floor(($2-1)/10)*10+5.5):($3*100) smooth unique with lines lw 1.5 lc rgb '#777777' title 'Frozen weights', \
     datafile index 7 using (floor(($2-1)/10)*10+5.5):($3*100) smooth unique with lines lw 1.5 lc rgb '#E69F00' title 'Activate weight learning'
unset multiplot
