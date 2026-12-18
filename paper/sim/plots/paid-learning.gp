load 'style.gp'
set output 'paid-learning.tex'
set multiplot layout 1,2 margins .100,.975,.220,.855 spacing .165,0
set title '(a) Late deviations'
set xlabel 'Uniform audits per window'
set ylabel 'Late deviations (\%)'
set xrange [-.12:4.12]
set yrange [0:105]
set xtics 0,1,4
set ytics 0,20,100
set key top right
set bars .55
plot 'late0.dat' using 1:2:3:4 with yerrorlines ls 5 dt 3 title '0 USD/MWh', \
     'late60.dat' using 1:2:3:4 with yerrorlines ls 2 dt 2 title '60 USD/MWh', \
     'late100.dat' using 1:2:3:4 with yerrorlines ls 1 title '100 USD/MWh'

set title '(b) Learning under inspection'
set xlabel 'Last window in block'
set ylabel 'Deviations (\%)'
set xrange [0:*]
set xtics autofreq
set key top right maxrows 2
plot 'paths.dat' using 1:2 with lines ls 1 title '1 uniform', \
     '' using 1:3 with lines ls 2 dt 2 title '1 adaptive', \
     '' using 1:4 with lines ls 3 dt 3 title '4 uniform', \
     '' using 1:5 with lines ls 4 dt 4 title '4 adaptive'
unset multiplot
unset output
