set term lua tikz standalone color size 6.5in,2.7in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/54-costly-mixed-sign-masking.dat"
set datafile commentschars "#"
set grid ytics
set key font ',7' samplen 1 opaque
set multiplot layout 1,2
set xlabel 'Masking-leg marginal cost'
set ylabel 'Linear gain'
plot datafile using ($2==0?$1:1/0):5 with linespoints pt 7 title 'One sign', \
     '' using ($2==1?$1:1/0):5 with linespoints pt 5 title 'Mixed signs'
set ylabel 'Rejection probability'
set yrange [0:1.05]
plot datafile using ($2==0?$1:1/0):6 with linespoints pt 7 title 'One sign', \
     '' using ($2==1?$1:1/0):6 with linespoints pt 5 title 'Mixed signs', \
     '' using ($2==0?$1:1/0):7:(1.96*$8) with yerrorbars pt 7 notitle, \
     '' using ($2==1?$1:1/0):7:(1.96*$8) with yerrorbars pt 5 notitle, \
     .8 with lines dt 2 title 'Target'
unset multiplot
