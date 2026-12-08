set term lua tikz standalone color size 8in,3in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/66-multi-repeated-learning.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set style fill solid .75 border -1
set boxwidth .32
set multiplot layout 1,2
set title '(a) Recurrent payoff'
set xrange [-.5:4.5]
set xtics ('Q0' 0,'Q1M' 1,'Q1' 2,'Q1L' 3,'SA' 4)
set yrange [0:1600]
set ylabel 'Joint payoff (USD/round)'
set boxwidth .6
set key bottom right
plot datafile using 1:2 with boxes lc rgb '#0072B2' title 'Learned', \
     1260 with lines dt 2 lc rgb '#555555' title 'Nash', \
     1500 with lines dt 3 lc rgb '#009E73' title 'Joint optimum'
set title '(b) Above-Nash outcomes'
set yrange [0:1.08]
set ylabel 'Fraction of runs'
set boxwidth .18
set key top right
plot datafile using ($1-.2):4 with boxes lc rgb '#0072B2' title 'Both above Nash', \
     '' using 1:5 with boxes lc rgb '#E69F00' title 'On-path gap $\leq 1, \
     '' using ($1+.2):6 with boxes lc rgb '#009E73' title 'All-state gap $\leq 1
unset multiplot
, \
     '' using ($1+.2):6 with boxes lc rgb '#009E73' title 'All-state gap <= 1'
unset multiplot

unset multiplot
, \
     '' using ($1+.2):6 with boxes lc rgb '#009E73' title 'All-state gap <= 1'
unset multiplot
