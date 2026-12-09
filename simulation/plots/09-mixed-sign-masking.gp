set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/09-mixed-sign-masking.dat"
set xlabel 'Withholding (MW)'
set ylabel 'Alarm probability'
set yrange [0:0.08]
set key top right opaque box font ',7' samplen 1
set grid ytics
plot datafile using 1:5 with lines lw 1.5 title 'Analytical alarm', \
     '' every 2 using 1:3:4 with yerrorbars pt 7 ps .4 title 'Monte Carlo'
