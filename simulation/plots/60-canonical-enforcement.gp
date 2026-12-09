set term lua tikz standalone color size 7.5in,3in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/60-canonical-enforcement.dat"
set datafile commentschars "#"
set grid ytics
set key font ',8' samplen 1 opaque
set multiplot layout 1,2
set ylabel 'Normalized fixed fine'
set xlabel 'Audit and sanction policy'
set xrange [-.5:5.5]
set xtics ("1" 0,"2" 1,"3" 2,"4" 3,"5" 4,"6" 5)
set boxwidth .65
set style fill solid .6 border
set yrange [0:*]
unset key
plot datafile index 0 using 0:4 with boxes lc rgb '#0072B2'
set autoscale x
set xtics auto
set xlabel 'Alarm audit probability'
set ylabel 'Conditional violation intensity'
set key top right
plot datafile index 1 every 4::0 using 1:5 with lines lw 1.5 title '$f_0/\sigma_c=1,\ \theta=0,\ W_k/\sigma_c=0$', \
     '' index 1 every 4::1 using 1:5 with lines lw 1.5 title '$f_0/\sigma_c=3,\ \theta=0,\ W_k/\sigma_c=0$', \
     '' index 1 every 4::2 using 1:5 with lines lw 1.5 title '$f_0/\sigma_c=3,\ \theta=1,\ W_k/\sigma_c=0$', \
     '' index 1 every 4::3 using 1:5 with lines lw 1.5 title '$f_0/\sigma_c=3,\ \theta=1,\ W_k/\sigma_c=2$'
unset multiplot
