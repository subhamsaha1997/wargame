load 'style.gp'
set output 'market.tex'
set multiplot layout 1,2 margins .100,.975,.220,.855 spacing .165,0
set title '(a) Daily review coverage'
set xlabel 'Units reviewed per day'
set ylabel 'Weighted gap captured (\%)'
set xrange [.5:10.5]
set yrange [0:62]
set xtics (1,3,5,10)
set ytics 0,10,60
set key top left
plot 'review.dat' using 1:2 with linespoints ls 1 title 'Uniform', \
     '' using 1:3 with linespoints ls 2 dt 2 title 'Volume', \
     '' using 1:4 with linespoints ls 3 title 'Recent gap $\times$ rate', \
     '' using 1:5 with linespoints ls 5 dt 3 title 'Hindsight'

set title '(b) Dispatch error'
set xlabel 'Allocation rule'
set ylabel 'Absolute error / total cuts'
set xrange [-.52:2.52]
set yrange [0:2.1]
set xtics ('Pro rata' 0,'Bid order' 1,'Two limits' 2)
set ytics 0,.5,2
set key top right
set boxwidth .32
plot 'dispatch.dat' using ($1-.17):2 with boxes ls 1 title 'Observed total', \
     '' using ($1+.17):3 with boxes ls 2 title 'Fitted total', \
     '' using ($1-.17):2:(sprintf("%.2f",$2)) with labels center offset char 0,.55 font ',8' notitle, \
     '' using ($1+.17):3:(sprintf("%.2f",$3)) with labels center offset char 0,.55 font ',8' notitle
unset multiplot
unset output
