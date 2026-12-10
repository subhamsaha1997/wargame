set term lua tikz standalone color size 8in,3.5in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/76-fleet-ablation.dat"
set datafile commentschars "#"
set grid xtics lc rgb '#dddddd'
set border 3
set tics nomirror out font ',8'
set style fill solid .80 border -1
set yrange [6.6:-.6]
set ytics ('Uniform' 0,'Binary alarm' 1,'Continuous omnibus' 2,'Weighted uniform' 3,'Fixed weights' 4,'Learned weights' 5,'Protected coverage' 6) font ',8'
set xlabel 'Unrecovered gain (kUSD)'
# Each panel uses its own scale; row order is identical across budgets.
set multiplot layout 1,3 margins .20,.97,.17,.88 spacing .045,0
set title '25 audits'
set xrange [0:70]
set xtics 0,20,60
plot datafile index 0 every ::0::6 using ($2/2000):($1%7):(0):($2/1000):($1%7-.28):($1%7+.28) with boxxyerrorbars lc rgb '#0072B2' notitle
unset ytics
set title '50 audits'
set xrange [0:40]
set xtics 0,10,40
plot datafile index 0 every ::7::13 using ($2/2000):($1%7):(0):($2/1000):($1%7-.28):($1%7+.28) with boxxyerrorbars lc rgb '#0072B2' notitle
set title '100 audits'
set xrange [0:2.5]
set xtics 0,.5,2.5
plot datafile index 0 every ::14::20 using ($2/2000):($1%7):(0):($2/1000):($1%7-.28):($1%7+.28) with boxxyerrorbars lc rgb '#0072B2' notitle
unset multiplot
