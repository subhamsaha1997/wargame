# Course-report plot. Run through make report-figures from the project root.
set term lua tikz standalone color size 7.0in,2.65in clip
root = system("printf '%s' \"${REPORT_DATA_DIR-}\"")
if (strlen(root)==0) root = "results"
set datafile commentschars "#"
set grid ytics lc rgb '#dddddd'
set border 3
set tics nomirror out font ',8'
set key font ',8' samplen 1 spacing .9 opaque
set style fill solid .80 border -1
set style line 1 lc rgb '#0072B2' lw 1.7 pt 7
set style line 2 lc rgb '#E69F00' lw 1.7 pt 5
set style line 3 lc rgb '#009E73' lw 1.7 pt 9
set style line 4 lc rgb '#CC79A7' lw 1.7 pt 11
set style line 5 lc rgb '#666666' lw 1.7 pt 13
a=root."/75-fleet-feasibility.dat"
b=root."/77-fleet-adaptation.dat"
# Column 20: conservative bound, 14: fine, 12: certified fraction, 6: audits.
# Extract the common bound directly from block 0. Avoid STATS_* variables,
# which are not reliably populated by all gnuplot installations.
bound_text = system("LC_ALL=C awk '/^# block 1/ {exit} $1 ~ /^[0-9]+$/ && NF >= 20 {if (!n) v=$20; if ($20-v>1e-8 || v-$20>1e-8) bad=1; n++} END {if (n!=18 || bad || v<=0) exit 1; printf \"%.17g\", v}' \"${REPORT_DATA_DIR:-results}/75-fleet-feasibility.dat\"")
if (GPVAL_SYSTEM_ERRNO != 0 || strlen(bound_text)==0) {
    exit error "Cannot read the common gain bound from experiment 75; check REPORT_DATA_DIR and DAT columns."
}
gmax = real(bound_text)
set multiplot layout 1,2
set title '(a) Stagewise feasibility'
set xlabel 'Audit budget'
set ylabel 'Fixed fine (USD)'
set xrange [40:160]
set xtics (50,100,150)
set yrange [0:2600]
set key top right
plot gmax*(500/x-1) with lines ls 5 title 'Uniform bound', a index 0 using (int($1)%2==1 && $12==1?$6:1/0):14 with points ls 3 ps 1.1 title 'Certified', '' index 0 using (int($1)%2==1 && $12==0?$6:1/0):14 with points ls 2 ps 1.1 title 'Not certified'
set title '(b) Response to monitor adaptation'
set xlabel 'Decision window'
set ylabel 'Violation fraction'
set xrange [1:50]
set xtics 10
set yrange [0:1.05]
set arrow 1 from 25.5, graph 0 to 25.5, graph 1 nohead dt 2 lc rgb '#777777'
set key top right
plot b index 1 using ($1==2?$2:1/0):4 with lines ls 5 dt 2 title 'Binary omnibus throughout', '' index 1 using ($1==3?$2:1/0):4 with lines ls 1 title 'Switch to adaptive weighted'
unset arrow 1
unset multiplot
