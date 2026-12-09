set term lua tikz standalone color size 8in,3.4in clip
file = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(file)==0) file = 'results/85-historical-window-scaling.dat'
set datafile commentschars '#'
set multiplot layout 1,2
set xlabel 'Window length (hours)'
set xtics (2,4,6,8,12,24)
set grid ytics
set key top left font ',8'
set ylabel 'Exposure (kUSD per episode)'
plot for [i=1:4] file index 0 using ($3==3 && $5==.1 && $4==i?$2:1/0):($8/1000) with linespoints title word('D0 Omnibus D1 D2',i)
set ylabel 'Hourly violation fraction'
set yrange [0:1]
plot for [i=1:4] file index 0 using ($3==3 && $5==.1 && $4==i?$2:1/0):10 with linespoints title word('D0 Omnibus D1 D2',i)
unset multiplot
