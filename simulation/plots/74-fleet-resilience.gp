set term lua tikz standalone color size 8in,3.5in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/74-fleet-resilience.dat"
set datafile commentschars "#"
set grid ytics
set style fill solid .75 border -1
set boxwidth .65
set xtics ('nominal/D0' 0,'nominal/D1' 1,'nominal/D2' 2,'nominal/D3' 3,'stationary/D0' 4,'stationary/D1' 5,'stationary/D2' 6,'stationary/D3' 7,'shift/D0' 8,'shift/D1' 9,'shift/D2' 10,'shift/D3' 11,'noise/D0' 12,'noise/D1' 13,'noise/D2' 14,'noise/D3' 15,'rare/D0' 16,'rare/D1' 17,'rare/D2' 18,'rare/D3' 19,'holdout/D0' 20,'holdout/D1' 21,'holdout/D2' 22,'holdout/D3' 23) rotate by -60 font ',6'
set xrange [-.7:23.7]
set multiplot layout 1,2
set ylabel 'Unrecovered gain (USD/episode)'
plot datafile index 0 using 1:2 with boxes lc rgb '#0072B2' notitle
set ylabel 'Violation fraction'
set yrange [0:1]
plot datafile index 0 using 1:5 with boxes lc rgb '#E69F00' notitle
unset multiplot
