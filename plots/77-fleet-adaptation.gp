set term lua tikz standalone color size 8in,3.5in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/77-fleet-adaptation.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set multiplot layout 1,2
set xlabel 'Window'
set ylabel 'Violation fraction'
set yrange [0:1]
set arrow 1 from 25, graph 0 to 25, graph 1 nohead dt 2 lc rgb '#777777'
plot for [j=2:5] datafile index 1 using (($1==j)?$2:1/0):4 with lines lw 1.5 title word("Belief-control Belief-switch Value-control Value-switch",j-1)
set ylabel 'Mean audit probability estimate'
plot for [j=2:5] datafile index 1 using (($1==j)?$2:1/0):8 with lines lw 1.5 title word("Belief-control Belief-switch Value-control Value-switch",j-1)
unset multiplot
