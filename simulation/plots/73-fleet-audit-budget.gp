set term lua tikz standalone color size 8in,4.5in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/73-fleet-audit-budget.dat"
set datafile commentschars "#"
set grid ytics
set style fill solid .75 border -1
set boxwidth .65
set xtics ('uniform/25' 0,'Binary omnibus/25' 1,'Fixed weighted/25' 2,'Adaptive weighted/25' 3,'Protected weighted/25' 4,'uniform/50' 5,'Binary omnibus/50' 6,'Fixed weighted/50' 7,'Adaptive weighted/50' 8,'Protected weighted/50' 9,'uniform/100' 10,'Binary omnibus/100' 11,'Fixed weighted/100' 12,'Adaptive weighted/100' 13,'Protected weighted/100' 14) rotate by -60 font ',6'
set xrange [-.7:14.7]
set multiplot layout 1,2
set ylabel 'Unrecovered gain (USD/episode)'
plot datafile index 0 using 1:2 with boxes lc rgb '#0072B2' notitle
set ylabel 'Violation fraction'
set yrange [0:1]
plot datafile index 0 using 1:5 with boxes lc rgb '#E69F00' notitle
unset multiplot
