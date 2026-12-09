set term lua tikz standalone color size 8in,3.1in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/84-historical-fleet-certification.dat"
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
set multiplot layout 1,2 margins .09,.97,.16,.94 spacing .13,.10
set xlabel 'Audit coverage (percent)'
set xtics (5,10,20)
set xrange [3:22]
set ylabel 'Certified windows (percent)'
set yrange [0:100]
set key top left font ',7'
plot for [i=1:3] datafile index 0 every 6::(2*i-1) using ($9/12):($8*100) w lp ls (6+i) title sprintf('%d USD',600*2**(i-1))
set ylabel 'Exposure (kUSD/episode)'
set yrange [0:*]
set key top right
plot datafile index 0 every 6::2 using ($9/12):($2/1000) w lp ls 5 title 'Adaptive weighted', \
     datafile index 0 every 6::3 using ($9/12):($2/1000) w lp ls 6 title 'Protected weighted'
unset multiplot
