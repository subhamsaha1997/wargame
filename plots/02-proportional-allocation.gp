set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/02-proportional-allocation.dat"
set xlabel 'Report deviation (MW)'
set ylabel 'Gain'
set key outside top center horizontal maxcols 2 font ',7' samplen 1
set grid ytics
plot datafile using ($1==1?$3:1/0):4 with lines lw 1.5 lc rgb '#0072B2' title 'Over: congested', \
     '' using ($1==2?$3:1/0):4 with lines dt 2 lw 1.5 lc rgb '#0072B2' title 'Over: boundary/open', \
     '' using ($1==1?$3:1/0):6 with lines lw 1.5 lc rgb '#D55E00' title 'Withhold: congested', \
     '' using ($1==2?$3:1/0):6 with lines dt 2 lw 1.5 lc rgb '#D55E00' title 'Withhold: boundary/open'
# Boundary and uncongested curves coincide throughout this example.
