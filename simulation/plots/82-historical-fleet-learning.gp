set term lua tikz standalone color size 4.5in,3.1in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/82-historical-fleet-learning.dat"
set datafile commentschars "#"
set xlabel 'Operating day'
set ylabel 'Violation rate (percent)'
set xrange [1:20]
set yrange [0:100]
set xtics 5
set grid ytics
set key top right font ',7'
plot datafile index 1 every ::200::219 using 2:($4*100) w lp pt 5 lc rgb '#6E7780' title 'Belief/D0', \
     datafile index 1 every ::240::259 using 2:($4*100) w lp pt 7 lc rgb '#E05A47' title 'Belief/D2', \
     datafile index 1 every ::220::239 using 2:($4*100) w l dt 2 lc rgb '#1F3855' title 'Action value/D0', \
     datafile index 1 every ::260::279 using 2:($4*100) w l dt 2 lc rgb '#E05A47' title 'Action value/D2'
