set term lua tikz standalone color size 6.5in,5.4in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/56-canonical-directional-weights.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set multiplot layout 3,1
set xrange [1:168]
set xtics 24
set xlabel 'Hour'
set ylabel 'Availability and claims (MW)'
set key top right
plot datafile using 1:2 with lines lw 1.4 title 'Honest availability', \
     '' using 1:3 with lines dt 2 title 'Forecast', \
     '' using 1:4 with lines title 'Other claims'
set ylabel 'Margin'
plot datafile using 1:5 with lines lw 1.4 title 'Export margin', 0 with lines dt 2 notitle
set ylabel 'Marginal gain'
plot datafile using 1:6 with lines lw 1.4 title 'Overstatement', \
     '' using 1:7 with lines lw 1.4 title 'Withholding'
unset multiplot
