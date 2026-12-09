set term lua tikz standalone color size 5in,3in clip
file = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(file)==0) file = 'results/86-historical-window-optimizer.dat'
set datafile commentschars '#'
set xlabel 'Window length (hours)'
set ylabel 'Action profiles (log scale)'
set logscale y
set xtics (2,4,6,8,12,24)
set xrange [1:25]
set grid ytics
plot 3**x with lines title 'Full enumeration', file using 1:2 with points pt 7 title 'Checked by enumeration'
