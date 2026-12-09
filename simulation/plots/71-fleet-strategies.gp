set term lua tikz standalone color size 8in,3.5in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/71-fleet-strategies.dat"
set datafile commentschars "#"
set grid ytics
set style fill solid .75 border -1
set boxwidth .65
set xtics ('truth/0' 0,'random/0' 1,'fixed/0' 2,'nash0/0' 3,'belief/0' 4,'q/0' 5,'truth/50' 6,'random/50' 7,'fixed/50' 8,'nash0/50' 9,'belief/50' 10,'q/50' 11) rotate by -60 font ',6'
set xrange [-.7:11.7]
set multiplot layout 1,2
set ylabel 'Unrecovered gain (USD/episode)'
plot datafile index 0 using 1:2 with boxes lc rgb '#0072B2' notitle
set ylabel 'Violation fraction'
set yrange [0:1]
plot datafile index 0 using 1:5 with boxes lc rgb '#E69F00' notitle
unset multiplot
