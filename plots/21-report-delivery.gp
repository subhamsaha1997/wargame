set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/21-report-delivery.dat"
set xlabel 'Illustrative case'
set ylabel 'Amount (MW)'
set xrange [0.5:5.5]
set xtics 1,1,5
set yrange [0:3]
set key top left opaque box font ',7' samplen 1
set grid ytics
plot datafile using ($1-0.16):5 with points pt 7 ps .8 lc rgb '#0072B2' title 'Report deviation', \
     '' using 1:7 with points pt 5 ps .8 lc rgb '#D55E00' title 'Unavailable reserve', \
     '' using ($1+0.16):10 with points pt 9 ps .8 lc rgb '#009E73' title 'Activation shortfall'
