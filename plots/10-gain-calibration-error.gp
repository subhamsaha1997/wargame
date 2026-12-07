set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/10-gain-calibration-error.dat"
set xlabel 'Uniform error bound $\epsilon$'
set ylabel 'Evasion value'
set key top left Left reverse opaque box font ',7' samplen 1
set grid ytics
plot datafile using 1:2 with lines lw 1.5 title 'Modeled value', \
     '' every 2 using 1:3 with points pt 7 ps .4 title 'Example true value', \
     '' using 1:5 with lines dt 2 lw 1.2 title 'Lower bound', \
     '' using 1:6 with lines dt 2 lw 1.2 title 'Upper bound'
