set term lua tikz standalone color size 3.5in,2.6in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/14-score-calibration.dat"
set xlabel 'Score bias'
set ylabel 'False-alarm probability'
set yrange [0:0.35]
set key top left Left reverse opaque box font ',7' samplen 1
set grid ytics
plot for [i=1:3] datafile using (abs($1-real(word('0.75 1.0 1.25',i)))<1e-6?$2:1/0):5 with lines lw 1.5 title sprintf('Std. ratio %s',word('0.75 1.0 1.25',i)), \
     0.05 with lines dt 2 lc rgb '#555555' title 'Nominal level'
