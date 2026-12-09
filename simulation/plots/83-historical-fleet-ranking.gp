set term lua tikz standalone color size 4.5in,3.1in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/83-historical-fleet-ranking.dat"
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
set grid ytics lc rgb '#dddddd'
set xlabel 'Audit coverage (percent)'
set ylabel 'Exposure (kUSD/episode)'
set xtics (5,10,20)
set xrange [3:22]
set yrange [0:*]
set key top right font ',7'
plot datafile index 0 every 5::0 using ($9/12):($2/1000) w lp ls 1 dt 2 title 'Uniform', \
     datafile index 0 every 5::1 using ($9/12):($2/1000) w lp ls 2 title 'Binary omnibus', \
     datafile index 0 every 5::2 using ($9/12):($2/1000) w lp ls 3 title 'Continuous omnibus', \
     datafile index 0 every 5::3 using ($9/12):($2/1000) w lp ls 4 title 'Fixed weighted', \
     datafile index 0 every 5::4 using ($9/12):($2/1000) w lp ls 5 title 'Adaptive weighted'
