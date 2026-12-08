set term lua tikz standalone color size 3.5in,4.4in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/45-historical-monitor-design.dat"
set multiplot layout 2,1
set ylabel 'Committed audit probability'
set yrange [-.05:1.05]
set key bottom left opaque box font ',7' samplen 1
set grid ytics
unset xlabel
set format x ''
plot datafile using (($1==3 && $2==0) ? $3 : 1/0):4 with linespoints pt 7 ps .5 lw 1.3 lc rgb '#0072B2' title 'Alarm-only', \
     '' using (($1==3 && $2==1) ? $3 : 1/0):4 with linespoints pt 6 ps .7 lw 1.0 lc rgb '#D55E00' title 'Uniform'
set format x '%g'
set xlabel 'Audit cost (USD per audit)'
set ylabel 'Monitor objective (USD per day)'
set yrange [0:*]
set key top left opaque box font ',7' samplen 1
plot datafile using (($1==3 && $2==0) ? $3 : 1/0):7 with linespoints pt 7 ps .5 lw 1.3 lc rgb '#0072B2' title 'Alarm-only', \
     '' using (($1==3 && $2==1) ? $3 : 1/0):7 with linespoints pt 6 ps .7 lw 1.0 lc rgb '#D55E00' title 'Uniform'
unset multiplot
