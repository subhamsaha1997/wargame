# Course-report storage extension. Run via make report-figures.
set term lua tikz standalone color size 7.0in,2.5in clip
root = system("printf '%s' \"${REPORT_DATA_DIR-}\"")
if (strlen(root)==0) root = "results"
a = root."/79-storage-incentives.dat"
b = root."/80-storage-observability.dat"
set datafile commentschars "#"
set grid ytics lc rgb '#dddddd'
set border 3
set tics nomirror out font ',8'
set key font ',7' samplen 1.2 spacing 1 opaque
set style fill solid .8 border -1
set style line 1 lc rgb '#0072B2' lw 1.7 pt 7
set style line 2 lc rgb '#E69F00' lw 1.7 pt 5
set style line 3 lc rgb '#666666' lw 1.7 pt 6
set multiplot layout 1,2 margins 0.10,0.97,0.20,0.88 spacing 0.14,0
set title '(a) Reporting incentives'
set xlabel 'Storage capacity (MWh)'
set ylabel 'Reporting advantage (USD)'
set xrange [-.6:2.6]
set xtics ('0' 0,'5' 1,'10' 2)
set yrange [0:220]
set ytics 0,50,200
set boxwidth .30
set key top center
plot a every ::0::2 using ($2/5-.17):5 with boxes ls 1 title 'Negative to positive', \
     a every ::3::5 using ($2/5+.17):5 with boxes ls 2 title 'Positive to negative'
set title '(b) Statistical observability'
set xlabel 'Component deviation (MW)'
set ylabel 'Rejection probability'
set xrange [-.5:10.5]
set xtics (0,5,10)
set yrange [0:1.10]
set ytics 0,.25,1
set key top left
# Models 0 and 1 coincide exactly. Stride selects each complete series.
# Lines show analytical power; open markers are paired MC estimates.
plot b every 4::0 using 1:4 with linespoints ls 3 title 'Aggregate / terminal', \
     b every 4::2 using 1:4 with linespoints ls 1 title '+SOC trajectory', \
     b every 4::3 using 1:4 with linespoints ls 2 title 'Separate components', \
     b every 4::0 using 1:5 with points ls 3 pt 6 ps 1.3 notitle, \
     b every 4::2 using 1:5 with points ls 1 pt 6 ps 1.3 notitle, \
     b every 4::3 using 1:5 with points ls 2 pt 4 ps 1.3 notitle
unset multiplot
