load 'style.gp'
set output 'compensation.tex'
set multiplot layout 1,2 margins .100,.975,.220,.855 spacing .165,0
set title '(a) Compensation baseline'
set xlabel 'Own report (MW)'
set ylabel 'Gross gain (USD)'
set xrange [19:41]
set yrange [-20:520]
set xtics 20,5,40
set ytics 0,100,500
set key top left
plot 'gain.dat' using 1:2 with linespoints ls 1 title 'Reported', \
     '' using 1:3 with linespoints ls 2 dt 2 title 'Verified'

set title '(b) Gain after a full award'
set xlabel 'Shared limit (MW)'
set ylabel 'Expected net gain (USD)'
set xrange [25:50]
set yrange [-70:70]
set xtics 25,5,50
set ytics -60,20,60
set key top right
set arrow from graph 0,first 0 to graph 1,first 0 nohead lc rgb '#666666' dt 3 back
plot 'range.dat' using 1:2:3 with filledcurves fs solid .13 noborder lc rgb '#0072B2' notitle, \
     '' using 1:3 with lines ls 1 title 'Maximum', \
     '' using 1:2 with lines ls 2 dt 2 title 'Minimum'
unset multiplot
unset output
