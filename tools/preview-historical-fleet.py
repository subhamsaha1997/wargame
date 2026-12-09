"""Optional LuaLaTeX/PGFPlots figure renderer for 81--84 if Gnuplot is unavailable.

The normal repository workflow remains the numbered Gnuplot recipes.
This renderer reads the same DAT files without modifying them or rerunning agents.
Colors follow the report's categorical palette and ColorBrewer for signed/ordered data.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile
import shutil
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PRE = r'''\documentclass[border=3pt]{standalone}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
% Report (Okabe--Ito) categorical colors; Dark2 purple for continuous omnibus.
\definecolor{uniform}{HTML}{0072B2}
\definecolor{binary}{HTML}{E69F00}
\definecolor{weighted}{HTML}{009E73}
\definecolor{adaptive}{HTML}{CC79A7}
\definecolor{protected}{HTML}{666666}
\definecolor{omnibus}{HTML}{7570B3}
% ColorBrewer Blues: increasing fine magnitude.
\definecolor{finelow}{HTML}{6BAED6}
\definecolor{finemid}{HTML}{3182BD}
\definecolor{finehigh}{HTML}{08519C}
% ColorBrewer RdBu, reversed: negative blue, zero neutral, positive red.
\pgfplotsset{colormap={signedgain}{rgb255(0cm)=(33,102,172); rgb255(1cm)=(103,169,207); rgb255(2cm)=(209,229,240); rgb255(3cm)=(247,247,247); rgb255(4cm)=(253,219,199); rgb255(5cm)=(239,138,98); rgb255(6cm)=(178,24,43)}}
\pgfplotsset{historical/.style={font=\small,tick label style={font=\scriptsize},label style={font=\small},legend style={font=\scriptsize,draw=none,fill=white,fill opacity=.95,text opacity=1},axis line style={black!75},tick style={black!75},grid=major,grid style={gray!20},enlarge x limits=false}}
\begin{document}\begin{tikzpicture}
'''
POST = r'\end{tikzpicture}\end{document}'+'\n'
NAMES = ('81-historical-fleet-regimes','82-historical-fleet-learning','83-historical-fleet-ranking','84-historical-fleet-certification')


def curve(x,y,style,label=''):
    coords=' '.join(f'({a:.10g},{b:.10g})' for a,b in zip(x,y))
    return r'\addplot['+style+'] coordinates {'+coords+'};\n'+(r'\addlegendentry{'+label+'}\n' if label else '')


def axis(opts,contents):
    return r'\begin{axis}[historical,'+opts+']\n'+contents+r'\end{axis}'+'\n'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-dir',type=Path,default=ROOT/'results')
    p.add_argument('--output-dir',type=Path,default=ROOT/'results/figures')
    a=p.parse_args();a.output_dir.mkdir(parents=True,exist_ok=True)
    tables=[]
    for n in NAMES:
        parts=(a.data_dir/(n+'.dat')).read_text().split('\n\n')
        tables.append([np.loadtxt(part.splitlines()) for part in parts if part.strip()])
    x=tables[0][0]; days=x[:,0]/24
    body=axis('at={(0,4.1cm)},anchor=south west,width=9cm,height=3.6cm,xmin=0,xmax=20,xticklabels=\\empty,ymin=0,ymax=280,ylabel={Total HSL (MW)},legend pos=north west',
              curve(days,x[:,2],'uniform,thick','Five-farm HSL')+curve([0,20],[156.95,156.95],'protected,dashed','Export limit'))
    body+=axis('at={(9.0cm,4.1cm)},anchor=south west,width=9cm,height=3.6cm,xmin=0,xmax=20,xticklabels=\\empty,ymin=-30,ymax=350,ylabel={Price (USD/MWh)}',
               curve(days,x[:,1],'binary,thick')+curve([0,20],[0,0],'protected,dashed'))
    # True signed gain magnitudes in a 5 x 480 raster, preserving the original hourly ordering.
    data='x y z\n'+'\n'.join(f'{d:.8f} {i+1} {g:.10g}' for i in range(5) for d,g in zip(days,x[:,8+i]))
    body+=axis(r'at={(0,0)},anchor=south west,width=18cm,height=4.2cm,xmin=-.020833,xmax=19.979167,ymin=.5,ymax=5.5,ytick={1,2,3,4,5},xlabel={Days since April 11, 2025},ylabel={Wind owner},grid=none,point meta min=-250,point meta max=250,colorbar,colorbar style={ylabel={Signed gain (USD)},ytick={-250,0,250}},colormap name=signedgain',
               r'\addplot[matrix plot*,mesh/cols=480,point meta=explicit] table[x=x,y=y,meta=z,row sep=\\]{'+data.replace('\n','\\\\\n')+r'\\};'+'\n')
    plots=[body]
    daily=tables[1][1]; style=['binary,thick,mark=square*','adaptive,thick,mark=*','binary,dashed,thick,mark=square','adaptive,dashed,thick,mark=o']; lines=''
    for i,label,st in zip((10,12,11,13),('Belief/D0','Belief/D2','Action value/D0','Action value/D2'),style):
        d=daily[daily[:,0]==i];lines+=curve(d[:,1],100*d[:,3],st,label)
    plots.append(axis('width=10.7cm,height=7.3cm,xmin=1,xmax=20,xtick={1,5,10,15,20},ymin=0,ymax=100,xlabel={Operating day},ylabel={Violation rate (\\%)},legend style={at={(.5,1.03)},anchor=south,legend columns=2,font=\\scriptsize}',lines))
    a83=tables[2][0]; lines=''
    for i,label,st in zip(range(5),('Uniform','D0','Continuous omni','D1','D2'),('uniform,dashed,mark=square','binary,thick,mark=square*','omnibus,thick,mark=triangle*','weighted,dashdotted,mark=diamond*','adaptive,very thick,mark=*')):
        d=a83[a83[:,10]==i];lines+=curve(d[:,8]/12,d[:,1]/1000,st,label)
    plots.append(axis('width=10.7cm,height=7.3cm,xmin=3,xmax=22,xtick={5,10,20},ymin=0,xlabel={Audit coverage (\\%)},ylabel={Exposure (kUSD/episode)},legend pos=north east',lines))
    a84=tables[3][0]; lines=''
    for f,st in zip((600,1200,2400),('finelow,dashed,thick,mark=square','finemid,thick,mark=triangle*','finehigh,very thick,mark=*')):
        d=a84[(a84[:,10]==5)&(a84[:,9]==f)];lines+=curve(d[:,8]/12,d[:,7]*100,st,f'{f} USD')
    body=axis('at={(0,0)},anchor=south west,width=9cm,height=6.0cm,xmin=3,xmax=22,xtick={5,10,20},ymin=0,ymax=100,xlabel={Audit coverage (\\%)},ylabel={Certified windows (\\%)},legend pos=north west',lines)
    lines=''
    for i,label,st in ((4,'D2','adaptive,very thick,mark=*'),(5,'D3','protected,thick,mark=square*')):
        d=a84[(a84[:,10]==i)&(a84[:,9]==1200)];lines+=curve(d[:,8]/12,d[:,1]/1000,st,label)
    body+=axis('at={(9.3cm,0)},anchor=south west,width=9cm,height=6.0cm,xmin=3,xmax=22,xtick={5,10,20},ymin=0,xlabel={Audit coverage (\\%)},ylabel={Exposure (kUSD/episode)},title={Fine: 1200 USD},legend pos=north east',lines)
    plots.append(body)
    for name,body in zip(NAMES,plots):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d);(path/'figure.tex').write_text(PRE+body+POST)
            proc=subprocess.run(['lualatex','-interaction=nonstopmode','-halt-on-error','figure.tex'],cwd=d,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
            if proc.returncode: raise RuntimeError(proc.stdout[-5000:])
            shutil.copyfile(path/'figure.pdf',a.output_dir/(name+'.pdf'))
        print(name+'.pdf',flush=True)


if __name__=='__main__':
    main()
