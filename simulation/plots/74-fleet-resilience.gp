set term lua tikz standalone color size 8in,4.5in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/74-fleet-resilience.dat"
set datafile commentschars "#"
set grid ytics
set style fill solid .75 border -1
set boxwidth .65
set xtics ('nominal/Binary omnibus' 0,'nominal/Fixed weighted' 1,'nominal/Adaptive weighted' 2,'nominal/Protected weighted' 3,'stationary/Binary omnibus' 4,'stationary/Fixed weighted' 5,'stationary/Adaptive weighted' 6,'stationary/Protected weighted' 7,'shift/Binary omnibus' 8,'shift/Fixed weighted' 9,'shift/Adaptive weighted' 10,'shift/Protected weighted' 11,'noise/Binary omnibus' 12,'noise/Fixed weighted' 13,'noise/Adaptive weighted' 14,'noise/Protected weighted' 15,'rare/Binary omnibus' 16,'rare/Fixed weighted' 17,'rare/Adaptive weighted' 18,'rare/Protected weighted' 19,'holdout/Binary omnibus' 20,'holdout/Fixed weighted' 21,'holdout/Adaptive weighted' 22,'holdout/Protected weighted' 23) rotate by -60 font ',6'
set xrange [-.7:23.7]
set multiplot layout 1,2
set ylabel 'Unrecovered gain (USD/episode)'
plot datafile index 0 using 1:2 with boxes lc rgb '#0072B2' notitle
set ylabel 'Violation fraction'
set yrange [0:1]
plot datafile index 0 using 1:5 with boxes lc rgb '#E69F00' notitle
unset multiplot
