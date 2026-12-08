set term lua tikz standalone color size 4.5in,4.1in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/57-canonical-blind-geometry.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
stats datafile using 2 nooutput
mu = STATS_max
set size ratio -1
set xrange [-1.25*mu:1.6*mu]
set yrange [-1.25*mu:1.25*mu]
set xlabel 'Whitened gain direction'
set ylabel 'Orthogonal direction'
set key top left
set xzeroaxis
set yzeroaxis
set arrow 1 from mu,-1.25*mu to mu,1.25*mu nohead dt 2 lw 1.5
plot datafile using 2:3 with filledcurves closed fs transparent solid 0.18 lc rgb '#0072B2' title 'Common blind region', \
     '' using 2:3 with lines lw 1.5 lc rgb '#0072B2' notitle, \
     '' every 360 using 2:3 with points pt 7 ps 1.3 lc rgb '#D55E00' title 'Tangency'
