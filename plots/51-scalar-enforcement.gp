set term lua tikz standalone color size 8.2in,2.8in clip
datafile = system("printf '%s' \"${DATAFILE-}\"")
if (strlen(datafile)==0) datafile = "results/51-scalar-enforcement.dat"
set datafile commentschars "#"
set grid ytics
set key font ',7' samplen 1 opaque
set multiplot layout 1,3
set xlabel 'Violation intensity'
set ylabel 'Utility (fine = 8)'
set xzeroaxis
set key top left
p(k) = k==0 ? 0.2 : (k==1 ? 0.5 : (k==2 ? 0.8 : 1.0))
plot for [k=0:3] datafile index 0 using (abs($1-p(k))<1e-9 && $2==8?$3:1/0):4 with lines lw 1.5 title sprintf("p=%.1f",p(k))
set xlabel 'Audit probability'
set ylabel 'Best violation intensity'
set title 'Solid: conditional; dashed: unrestricted' font ',7'
set key top right
plot for [k=0:3] datafile index 1 every 4::k using 1:3 with linespoints pt (k+4) lc (k+1) title sprintf("F=%d",4*k), \
     for [k=0:3] datafile index 1 every 4::k using 1:5 with linespoints dt 2 pt 2 lc (k+1) notitle
unset title
set xlabel 'Gain-score uncertainty'
set ylabel 'Deterrent fixed fine'
set key top left
plot for [k=0:3] datafile index 2 using (abs($1-p(k))<1e-9?$2:1/0):3 with linespoints pt (k+4) title sprintf("p=%.1f",p(k))
unset multiplot
