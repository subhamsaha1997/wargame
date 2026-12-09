set term lua tikz standalone color size 3.5in,4.2in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/36-strategic-soc-trajectory.dat"
set multiplot layout 2,1
set ylabel 'SOC reporting illustration (MWh)'
set key top left opaque box font ',7' samplen 1
set grid ytics
unset xlabel
set format x ''
plot datafile using 1:2 with lines lw 1.5 lc rgb '#0072B2' title 'Physical SOC', \
     '' using 1:3 with lines dt 2 lw 1.4 lc rgb '#555555' title 'Reserve floor', \
     '' using 1:11 with lines dt 3 lw 1.2 lc rgb '#CC79A7' title 'Full concealment', \
     '' using 1:4 with lines dt 2 lw 1.3 lc rgb '#D55E00' title 'Chosen report', \
     '' using 1:5 with points pt 7 ps .3 lc rgb '#009E73' title 'SOC reference'
set format x '%g'
set xlabel 'Hour of day'
set ylabel 'Monitor events'
set yrange [0:5]
set ytics ('Chosen alarm' 1,'Chosen audit' 2,'Conceal alarm' 3,'Conceal audit' 4)
unset key
plot datafile using 1:($8==1 ? 1 : 1/0) with points pt 7 ps .7 lc rgb '#0072B2', \
     '' using 1:($9==1 ? 2 : 1/0) with points pt 5 ps .7 lc rgb '#0072B2', \
     '' using 1:($12==1 ? 3 : 1/0) with points pt 7 ps .7 lc rgb '#D55E00', \
     '' using 1:($13==1 ? 4 : 1/0) with points pt 5 ps .7 lc rgb '#D55E00'
unset multiplot
