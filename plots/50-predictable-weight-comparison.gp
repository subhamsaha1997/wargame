set term lua tikz standalone color size 8.2in,2.8in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/50-predictable-weight-comparison.dat"
set datafile commentschars "#"
set grid ytics
set key font ',7' samplen 1 opaque
set multiplot layout 1,3
labels='Oracle Envelope Forecast Missed-regime'
set xlabel 'Reference SD (MW)'
set ylabel 'Mean evasion / oracle'
set key top right
plot for [k=0:3] datafile index 0 using ($2==4 && $3==k?$1:1/0):5 with linespoints pt (k+4) title word(labels,k+1), \
     for [w=8:16:8] datafile index 0 using ($2==w && $3==1?$1:1/0):5 with linespoints dt 2 title sprintf("Envelope width %d",w)
set ylabel 'Missed profitable windows'
set yrange [-.03:1.05]
unset key
plot for [k=0:3] datafile index 0 using ($2==4 && $3==k?$1:1/0):7 with linespoints pt (k+4) notitle
set ylabel 'Honest-point alarm rate'
set yrange [0:.075]
plot for [k=0:3] datafile index 0 using ($2==4 && $3==k?$1:1/0):8:(1.96*$9) with yerrorlines pt (k+4) notitle, \
     .05 with lines dt 2 lc rgb '#777777' notitle
unset multiplot
