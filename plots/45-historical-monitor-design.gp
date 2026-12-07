set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/45-historical-monitor-design.dat"
set xlabel 'Audit cost (USD per audit)'
set ylabel 'Chosen audit probability'
set yrange [-.05:1.05]
set key top right opaque box font ',7' samplen 1
set grid ytics
plot datafile using (($1==3 && $2==0) ? $3 : 1/0):4 with linespoints pt 7 ps .5 lw 1.3 lc rgb '#0072B2' title 'Alarm-only', \
     '' using (($1==3 && $2==1) ? $3 : 1/0):4 with linespoints pt 5 ps .5 lw 1.3 lc rgb '#D55E00' title 'Uniform'
