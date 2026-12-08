set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/37-historical-gain-weights.dat"
set xlabel 'Report deviation $\ell-\hat q$ (MW)'
set ylabel 'Reporting gain (USD per interval)'
set key top left opaque box font ',7' samplen 1
set grid ytics
plot datafile using 7:8 with points pt 7 ps .18 lc rgb '#0072B2' title 'Exact gain', \
     '' using 7:9 with points pt 5 ps .18 lc rgb '#D55E00' title 'Truncated local gain', \
     0 with lines dt 3 lc rgb '#777777' notitle
