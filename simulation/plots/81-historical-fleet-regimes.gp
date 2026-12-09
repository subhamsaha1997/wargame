set term lua tikz standalone color size 8in,3.4in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/81-historical-fleet-regimes.dat"
set datafile commentschars "#"
set multiplot layout 2,1 margins .10,.88,.13,.95 spacing .10,.12
set xrange [0:20]
set xtics 0,5,20
set grid ytics
set ylabel 'Total HSL (MW)'
set yrange [0:280]
set y2range [-30:350]
set y2tics 100
set y2label 'Price (USD/MWh)'
set key top left font ',7'
plot datafile using ($1/24):3 w l lw 1.3 lc rgb '#1F3855' title 'Total HSL', 156.95 w l dt 2 lc rgb '#6E7780' title 'Export limit', datafile using ($1/24):2 axes x1y2 w l lc rgb '#E05A47' title 'Price'
unset y2tics
unset y2label
unset grid
set yrange [.5:5.5]
set ytics 1,1,5
set ylabel 'Wind owner'
set xlabel 'Days since Apr. 11, 2025'
set cbrange [-250:250]
set cblabel 'Signed gain (USD)'
set palette defined (-250 '#1F3855',0 '#FFFFFF',250 '#E05A47')
plot for [i=1:5] datafile using ($1/24):(i):(column(i+8)) with points pt 5 ps .32 lc palette notitle
unset multiplot
