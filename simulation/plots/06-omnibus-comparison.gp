set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/06-omnibus-comparison.dat"
set xlabel 'Window dimension $T$'
set ylabel 'Evasion-value ratio'
set logscale x 2
set grid ytics
set key top left Left reverse opaque box font ',7' samplen 1
plot datafile using 1:2 with linespoints lw 1.5 pt 7 ps .5 title 'Exact ratio', \
     '' using 1:3 with lines dt 2 lw 1.5 title 'Asymptotic'
