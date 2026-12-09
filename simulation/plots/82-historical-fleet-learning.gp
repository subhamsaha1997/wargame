set term lua tikz standalone color size 4.5in,3.1in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/82-historical-fleet-learning.dat"
set datafile commentschars "#"
# Categorical colors match course-report Fig. 4(a) (Okabe--Ito).
# Continuous omnibus uses Okabe--Ito sky blue.
set style line 1 lc rgb '#0072B2' lw 1.7 pt 6
set style line 2 lc rgb '#E69F00' lw 1.7 pt 5
set style line 3 lc rgb '#56B4E9' lw 1.7 pt 9 dt 2
set style line 4 lc rgb '#009E73' lw 1.7 pt 11 dt 3
set style line 5 lc rgb '#CC79A7' lw 1.9 pt 7
set style line 6 lc rgb '#666666' lw 1.7 pt 5
# Ordered fine levels use Okabe--Ito sky blue, blue and black.
set style line 7 lc rgb '#56B4E9' lw 1.7 pt 4 dt 2
set style line 8 lc rgb '#0072B2' lw 1.7 pt 9
set style line 9 lc rgb '#000000' lw 1.9 pt 7
set xlabel 'Operating day'
set ylabel 'Violation rate (percent)'
set xrange [1:20]
set yrange [0:100]
set xtics 5
set grid ytics lc rgb '#dddddd'
set key outside top center vertical maxrows 4 font ',7'
# Defense = hue; learner = marker fill and line style.
plot datafile index 1 every ::200::219 using 2:($4*100) w lp ls 2 title 'Belief: Binary omnibus', \
     datafile index 1 every ::240::259 using 2:($4*100) w lp ls 5 title 'Belief: Adaptive weighted', \
     datafile index 1 every ::220::239 using 2:($4*100) w lp ls 2 dt 2 pt 4 title 'Action value: Binary omnibus', \
     datafile index 1 every ::260::279 using 2:($4*100) w lp ls 5 dt 2 pt 6 title 'Action value: Adaptive weighted'
