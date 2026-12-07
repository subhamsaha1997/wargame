set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/17-participation.dat"
set xlabel 'Reserve price (synthetic units)'
set ylabel 'Profit relative to energy only'
set key top left opaque box font ',7' samplen 1
set grid ytics
plot datafile using 1:($3-$2) with lines lw 1.5 lc rgb '#D55E00' title 'Forced 4 MW', \
     '' using 1:($6-$2) with lines dt 2 lw 1.5 lc rgb '#555555' title 'Best binary choice', \
     '' using 1:($4-$2) with lines lw 1.5 lc rgb '#0072B2' title 'Flexible choice', \
     0 with lines dt 3 lc rgb '#888888' notitle
