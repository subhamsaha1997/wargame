set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/30-historical-soc-screen.dat"
set xlabel 'Simulated reporting policy'
set ylabel 'Alarm probability'
set xrange [-.6:1.6]
set yrange [0:1]
set xtics ('Honest' 0, 'Conceal' 1)
set key top left opaque box font ',7' samplen 1
set grid ytics
set boxwidth .24
set style fill solid .8
plot datafile using ($1-.13):6 with boxes lc rgb '#0072B2' title 'Shortfall hours', \
     '' using ($1+.13):7 with boxes lc rgb '#D55E00' title 'No shortfall hours'
