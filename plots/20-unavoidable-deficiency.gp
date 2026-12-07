set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/20-unavoidable-deficiency.dat"
set xlabel 'Reserve award (MW)'
set ylabel 'Unavailable reserve (MW)'
set key top left opaque box font ',7' samplen 1
set grid ytics
plot datafile using (($1==1) ? $2 : 1/0):3 with linespoints pt 7 ps .45 dt 2 lw 1.3 lc rgb '#0072B2' title 'Minimum, SOC 1', \
     '' using (($1==1) ? $2 : 1/0):4 with linespoints pt 7 ps .45 lw 1.3 lc rgb '#0072B2' title 'Selected, SOC 1', \
     '' using (($1==5) ? $2 : 1/0):3 with linespoints pt 5 ps .45 dt 2 lw 1.3 lc rgb '#D55E00' title 'Minimum, SOC 5', \
     '' using (($1==5) ? $2 : 1/0):4 with linespoints pt 5 ps .45 lw 1.3 lc rgb '#D55E00' title 'Selected, SOC 5'
