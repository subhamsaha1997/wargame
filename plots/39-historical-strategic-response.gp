set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/39-historical-strategic-response.dat"
set xlabel 'Audit probability given alarm'
set ylabel 'Fraction of windows: violation chosen'
set xrange [0:1]
set yrange [0:1]
set key top right opaque box font ',7' samplen 1
set grid ytics
plot datafile using (($1==0 && $2==100) ? $3 : 1/0):4 with linespoints pt 7 ps .5 lw 1.3 lc rgb '#0072B2' title 'Aligned: true $c$', \
     '' using (($1==1 && $2==100) ? $3 : 1/0):4 with linespoints pt 5 ps .5 lw 1.3 lc rgb '#D55E00' title 'Aligned: lagged $\hat c$'
