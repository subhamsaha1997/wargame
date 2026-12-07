set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/07-penalty-design.dat"
stats datafile using 7 nooutput
f = STATS_mean
set xlabel 'Normalized excess gain $\mu$'
set ylabel 'Expected utility'
set key bottom left Left reverse opaque box font ',7' samplen 1
set grid ytics
plot for [i=1:4] datafile using (abs($1-(i==1?0:i==2?.5*f:i==3?f:1.2*f))<1e-6?$2:1/0):3 with lines lw 1.4 title word('0 0.5f* f* 1.2f*',i), \
     0 with lines dt 2 lc rgb '#555555' notitle
# f denotes the numerical deterrence threshold.
