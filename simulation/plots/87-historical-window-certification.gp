set term lua tikz standalone color size 8in,3.4in clip
file = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(file)==0) file = 'results/87-historical-window-certification.dat'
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
set ylabel 'Certified windows (percent)'
set yrange [0:100]
# smooth unique filters undefined rows and sorts each selected series by T.
# Each selected series has one row per T, so no data are averaged.
plot file index 0 using ($4==5 && $5==.2 && $7==0?$2:1/0):(100*$12) smooth unique with linespoints ls 8 dt 2 pt 5 title 'Fixed fine', \
     file index 0 using ($4==5 && $5==.2 && ($7==1 || $2==2)?$2:1/0):(100*$12) smooth unique with linespoints ls 9 title 'Scaled fine'
set ylabel 'Exposure (kUSD per episode)'
set yrange [0:*]
plot for [i=4:5] file index 0 using ($4==i && $5==.2 && $7==0?$2:1/0):($8/1000) smooth unique with linespoints ls (i+1) dt 2 title (i==4?"Adaptive weighted, fixed fine":"Protected weighted, fixed fine"), \
     for [i=4:5] file index 0 using ($4==i && $5==.2 && ($7==1 || $2==2)?$2:1/0):($8/1000) smooth unique with linespoints ls (i+1) dt 1 title (i==4?"Adaptive weighted, scaled fine":"Protected weighted, scaled fine")
unset multiplot
