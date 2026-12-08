set term lua tikz standalone color size 8in,3.5in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/76-fleet-ablation.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set style fill solid .75 border -1
set boxwidth .65
set xrange [-.5:6.5]
set xtics ('Uniform' 0,'Alarm' 1,'Residual' 2,'Weighted uniform' 3,'Fixed weighted' 4,'Learned' 5,'Protected' 6) rotate by -45 font ',8'
set ylabel 'Unrecovered gain (USD)'
plot datafile index 0 using 1:2 with boxes lc rgb '#0072B2' notitle
