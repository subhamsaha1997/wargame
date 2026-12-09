set term lua tikz standalone color size 8in,3.5in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/73-fleet-audit-budget.dat"
set datafile commentschars "#"
set grid ytics
set style fill solid .75 border -1
set boxwidth .65
set xtics ('uniform/25' 0,'D0/25' 1,'D1/25' 2,'D2/25' 3,'D3/25' 4,'uniform/50' 5,'D0/50' 6,'D1/50' 7,'D2/50' 8,'D3/50' 9,'uniform/100' 10,'D0/100' 11,'D1/100' 12,'D2/100' 13,'D3/100' 14) rotate by -60 font ',6'
set xrange [-.7:14.7]
set multiplot layout 1,2
set ylabel 'Unrecovered gain (USD/episode)'
plot datafile index 0 using 1:2 with boxes lc rgb '#0072B2' notitle
set ylabel 'Violation fraction'
set yrange [0:1]
plot datafile index 0 using 1:5 with boxes lc rgb '#E69F00' notitle
unset multiplot
