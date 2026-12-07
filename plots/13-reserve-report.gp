set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/13-reserve-report.dat"
set xlabel 'Report deviation (MW)'
set ylabel 'Reserve payoff gain'
set key top left Left reverse opaque box font ',7' samplen 1
set grid ytics
plot for [i=1:3] datafile using ($1==i?$2:1/0):3 with lines lw 1.5 title sprintf('Charge $f=%d$',i), \
     0 with lines dt 2 lc rgb '#555555' notitle
