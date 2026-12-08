set term lua tikz standalone color size 5.5in,3in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/68-multi-audit-selection.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set style fill solid .75 border -1
set boxwidth .32
set xrange [-.5:3.5]
set xtics ('Population' 0,'Naive' 1,'IPW' 2,'HT' 3)
set yrange [0:16]
set ylabel 'Estimated gain slope (USD/MWh)'
set key top right
plot datafile using ($1-.17):2 with boxes lc rgb '#0072B2' title 'Hour 1', \
     '' using ($1+.17):3 with boxes lc rgb '#E69F00' title 'Hour 2'
