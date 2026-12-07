set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/27-integrated-pipeline.dat"
set xlabel 'Report deviation (MW)'
set ylabel 'Gain (synthetic units)'
set y2label 'Probability'
set y2range [0:1]
set y2tics 0,.2,1
set key top left opaque box font ',7' samplen 1
set grid ytics
plot datafile using 3:7 axes x1y1 with linespoints pt 7 ps .35 lw 1.5 lc rgb '#0072B2' title 'Gain before sanction', \
     '' using 3:11 axes x1y1 with linespoints pt 5 ps .35 lw 1.5 lc rgb '#D55E00' title 'Expected net gain', \
     '' using 3:8 axes x1y2 with lines dt 2 lw 1.5 lc rgb '#009E73' title 'Alarm probability', \
     '' using 3:9 axes x1y2 with lines dt 3 lw 1.5 lc rgb '#CC79A7' title 'Audit probability'
