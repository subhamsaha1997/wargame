load 'style.gp'
set output 'identification.tex'
set multiplot layout 1,2 margins .100,.975,.220,.855 spacing .165,0
set title '(a) What the owner can infer'
set xlabel 'Shared limit (MW)'
set ylabel 'Owner-windows (\%)'
set xrange [-.52:2.52]
set yrange [0:105]
set xtics ('125' 0,'175' 1,'200' 2)
set ytics 0,20,100
set boxwidth .225
set key top left
plot 'signals.dat' using ($0-.24):2 with boxes ls 1 title 'Best gain unknown', \
     '' using 0:3 with boxes ls 2 title 'Decision ambiguous', \
     '' using ($0+.24):4 with boxes ls 3 title 'Ambiguous with profit', \
     for [j=2:4] '' using ($0+.24*(j-3)):(column(j)):(column(j)<1?sprintf("%.2f",column(j)):"") \
       with labels rotate by 90 left offset char 0,.5 font ',8' tc rgb '#333333' notitle

set title '(b) Inspection requirements'
set xlabel 'Compensation (USD/MWh)'
set ylabel 'Audits per window'
set xrange [-4:104]
set yrange [-.15:4.6]
set xtics 0,20,100
set ytics 0,1,4
set key top left
plot 'quotas.dat' using 1:2 with linespoints ls 1 title 'Deter, reported', \
     '' using 1:3 with linespoints ls 2 dt 2 title 'Identify at all higher risks', \
     '' using 1:4 with linespoints ls 3 dt 3 title 'Deter, verified'
unset multiplot
unset output
