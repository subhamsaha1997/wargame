set term lua tikz standalone color size 7in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/79-storage-incentives.dat"
set datafile commentschars "#"
set border 3
set tics nomirror out
set grid ytics
set style fill solid .8 border -1
set boxwidth 1.4
set xrange [-3:13]
set xtics (0,5,10)
set xlabel 'Storage energy capacity (MWh)'
set ylabel 'Reporting advantage (USD)'
set yrange [0:210]
set key top left
plot datafile using ($1==0?$2-.8:1/0):5 with boxes lc rgb '#0072B2' title 'Negative then positive margin', \
     datafile using ($1==1?$2+.8:1/0):5 with boxes lc rgb '#E69F00' title 'Positive then negative margin'
