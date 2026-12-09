set term lua tikz standalone color size 8in,3.4in clip
file = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(file)==0) file = 'results/85-historical-window-scaling.dat'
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
set multiplot layout 1,2
set xlabel 'Window length (hours)'
set xtics (2,4,6,8,12,24)
set grid ytics lc rgb '#dddddd'
set key top left font ',8'
set ylabel 'Exposure (kUSD per episode)'
# Each dimension has 12 arms; select one contiguous curve by stride.
plot for [i=1:4] file index 0 every 12::i using 2:($8/1000) with linespoints ls (i+1) title (i==1?"Binary omnibus":i==2?"Continuous omnibus":i==3?"Fixed weighted":"Adaptive weighted")
set ylabel 'Hourly violation fraction'
set yrange [0:1]
plot for [i=1:4] file index 0 every 12::i using 2:10 with linespoints ls (i+1) title (i==1?"Binary omnibus":i==2?"Continuous omnibus":i==3?"Fixed weighted":"Adaptive weighted")
unset multiplot
