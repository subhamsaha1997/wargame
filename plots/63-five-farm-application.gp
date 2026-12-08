set term lua tikz standalone color size 8.2in,2.8in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/63-five-farm-application.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set multiplot layout 1,3
set style data histograms
set style histogram clustered gap 1
set style fill solid 0.7 border -1
set boxwidth 0.85
set xtics nomirror
set xlabel 'Wind farm'
set ylabel 'Mean exact evasion'
set key top left
plot datafile index 1 using 2:xtic(1) title 'Aligned', '' index 1 using 3 title 'Omnibus', '' index 1 using 4 title 'Lagged weights'
set style data points
unset xtics
set xtics 4
set xrange [0:21]
set xlabel 'Operating day'
set ylabel 'Opposite-score shift'
set key top left
plot datafile index 0 using (($3==20 && $4==5)?$1:1/0):22 with points pt 7 ps 0.6 title 'Farm-day', 3 with lines dt 2 lc rgb '#777777' title 'Three SD'
set autoscale x
set xlabel 'Opposite-score shift'
set ylabel 'Normalized fixed fine'
set key bottom right
plot datafile index 0 using (($3==20 && $4==5 && $5>0)?$22:1/0):26 with points pt 7 ps 0.7 title 'Achievable lower bound', '' index 0 using (($3==20 && $4==5 && $5>0)?$22:1/0):27 with points pt 5 ps 0.7 title 'Sufficient upper bound'
unset multiplot
