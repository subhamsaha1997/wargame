set term lua tikz standalone color size 5.5in,3in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/67-multi-monitor-coverage.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set style fill solid .75 border -1
set boxwidth .32
set xrange [-.5:1.5]
set xtics ('Both hours' 0,'First hour only' 1)
set yrange [0:330]
set ylabel 'Gain (USD/window)'
set key top left
plot datafile using ($1-.17):2 with boxes lc rgb '#0072B2' title 'Raw incremental', \
     '' using ($1+.17):3 with boxes lc rgb '#E69F00' title 'Unrecovered before fine'
