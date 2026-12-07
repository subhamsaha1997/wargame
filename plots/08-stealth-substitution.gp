set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/08-stealth-substitution.dat"
set xlabel 'Audit probability'
set ylabel 'Probability'
set y2label 'Best deviation $\mu$'
set yrange [0:1.05]
set y2range [0:7]
set y2tics
set key outside top center horizontal maxcols 2 font ',7' samplen 1
set grid ytics
plot datafile using 1:3 with lines lw 1.5 title 'Alarm', \
     '' using 1:4 with lines dt 2 lw 1.5 title 'Sanction', \
     '' every 4 using 1:5:6 with yerrorbars pt 7 ps .4 title 'Sanction MC', \
     '' using 1:2 axes x1y2 with lines lw 1.5 title 'Best $\mu$'
