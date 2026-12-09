set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/01-physical-capability.dat"
set xlabel 'Hour'
set ylabel 'Power (MW)'
set y2label 'State of charge (MWh)'
set y2tics
set key outside top center horizontal maxcols 2 font ',7' samplen 1
set grid ytics
set yrange [0:*]
set y2range [0:80]
# Show the first three days of the first replication; change as needed.
set xrange [0:72]
plot datafile using ($1==1?$2:1/0):3 with lines lw 1.2 title 'Wind', \
     '' using ($1==1?$2:1/0):5 with lines lw 1.5 title 'Upward reserve', \
     '' using ($1==1?$2:1/0):6 with lines lw 1.2 title 'Downward reserve', \
     '' using ($1==1?$2:1/0):7 with lines dt 2 lw 1.2 title 'Line-only upward', \
     '' using ($1==1?$2:1/0):4 axes x1y2 with lines dt 3 lw 1.2 title 'State of charge'
