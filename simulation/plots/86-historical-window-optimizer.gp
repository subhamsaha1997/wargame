set term lua tikz standalone color size 5in,3in clip
file = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(file)==0) file = 'results/86-historical-window-optimizer.dat'
set datafile commentschars '#'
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
set xlabel 'Window length (hours)'
set ylabel 'Action profiles (log scale)'
set logscale y
set xtics (2,4,6,8,12,24)
set xrange [1:25]
set grid ytics lc rgb '#dddddd'
plot 3**x with lines ls 6 dt 2 title 'Full enumeration', file using 1:2 with points ls 1 pt 7 title 'Checked by enumeration'
