"""Rebuild the three-page brief for the bundled reference run only."""
import matplotlib
matplotlib.use('Agg')
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
import matplotlib.pyplot as plt
from plot import NAVY,GRAY,TEAL,BLUE,GOLD,threshold,behavior,monitor,dynamics
from core.data import ROOT


def txt(x,y,s,size=10,col=NAVY,bold=False,**kw):
    return fig.text(x,1-y,s,size=size,color=col,va='top',weight='bold' if bold else 'normal',
                    linespacing=1.42,**kw)


def start(n,label,title):
    global fig
    fig=plt.figure(figsize=(8.5,11))
    txt(.085,.05,'GENERATOR–MONITOR GAME    /    SCOTLAND',9,TEAL,True)
    txt(.92,.05,label,9,GRAY,True,ha='right')
    fig.add_artist(Line2D([.085,.92],[.924,.924],lw=.7,color='#b4cbd3',transform=fig.transFigure))
    txt(.083,.098,title,21,NAVY,True)
    txt(.085,.951,'Scottish wind payments     /     2024 and 2025     /     Reference experiments 113–119',8,GRAY)
    txt(.92,.951,f'{n}   /   3',8,TEAL,True,ha='right')


def table(top,xs,rows):
    for i,row in enumerate(rows):
        for j,val in enumerate(row):
            txt(xs[j],top+i*.032,val,9.3,TEAL if i==0 else NAVY,i==0,ha='right' if j else 'left')
        y=1-top-i*.032-.022
        fig.add_artist(Line2D([.085,.92],[y,y],lw=.55,color='#cddde1',transform=fig.transFigure))


def end():
    pdf.savefig(fig)
    plt.close(fig)


with PdfPages(ROOT/'scottish-wind-results.pdf',metadata={'Title':'Scottish wind payments and reporting incentives'}) as pdf:
    start(1,'01    /    OBSERVED PAYMENTS','What Scottish wind generators were paid')
    txt(.085,.154,'Britain’s Balancing Mechanism can pay a wind generator for an accepted reduction.\nThe data establish a payment channel. They cannot establish how much a generator\ncould have produced, whether it overstated capability, or why each bid was accepted.',11)
    txt(.085,.24,'Positive cashflows with matching reduction volumes',12,TEAL,True)
    table(.272,[.085,.33,.46,.61,.77,.914],[
        ['Year','Unit-periods','Units','TWh','£ million','£/MWh'],
        ['2024','204,270','115','7.174','343.29','47.85'],
        ['2025','231,887','120','9.073','338.23','37.28']])
    txt(.085,.382,'Each row in the source is one balancing unit in one half-hour. Units can belong to the same\nwind farm. We matched signed reductions by unit, settlement date and period, accepting a\ndifference of up to 0.01 MWh after converting MW to half-hour energy. The sample covers\n87.45% and 90.88% of positive-payment MWh in the Scottish extract. Rates divide total\npositive cash by matched volume. They are indicative and exclude reverse payments.',10)
    txt(.085,.515,'At what rates could a larger report pay?',12,TEAL,True)
    threshold(fig.add_axes([.16,.26,.73,.178]))
    txt(.085,.811,'One modeled 30-minute period. A 20 MW generator can request 25 MW at a 30 MW limit.\nWith a £1,200 fine and 5% inspection risk, the ambiguity threshold is £35.37/MWh. Of matched\nunit-periods, 58.28% in 2024 and 51.55% in 2025 exceed it. Weighting by MWh gives 47.56%\nand 47.64%. These are comparisons of prices to a model threshold, not observed violations.',9.7)
    txt(.085,.909,'Sources and assumptions on page 3. Full payment and sensitivity tables are in experiments 113 and 114.',8.5,GRAY)
    end()

    start(2,'02    /    SIMULATED BEHAVIOR','How compensation changes reporting')
    txt(.085,.155,'Ten synthetic generators share 125 MW. Each learns from its own settlement. The monitor\ninspects one owner uniformly per two-hour window. Overstatement means reporting above\ncapability in at least one hour. Whiskers show 95% Monte Carlo intervals over 100 episodes.',10)
    behavior(fig.add_axes([.306,.555,.592,.19]))
    txt(.085,.512,'The hourly path matters',12,TEAL,True)
    txt(.085,.545,'Relative to energy only, paying on report minus award raised overstatement by 24.50 percentage\npoints in 2024 (95% paired interval 23.84 to 25.16) and 19.65 in 2025 (18.88 to 20.41). Replacing\nthe hourly path by its arithmetic mean lowered overstatement to 19.02% and 17.49%. The means\nare £41.38 and £30.92/MWh. Page 1 weights rates by volume across the full matched sample.',9.7)
    txt(.085,.643,'What happens when assumptions change?',12,TEAL,True)
    table(.68,[.085,.707,.913],[['Reported minus energy only, percentage points','2024','2025'],
        ['Reference design','+24.50','+19.65'],['Both energy margins positive','+44.49','+34.16'],
        ['Double the fine to £2,400','+3.87','+2.31'],
        ['Assume zero payment in omitted windows','+17.63','+14.61']])
    txt(.085,.852,'The verified rule caps the eligible baseline at capability and requires an independent measurement.\nIt yields 9.80% and 12.32% overstatement. Measurement costs are excluded. Under the reported\nrule, shuffling intact blocks changes overstatement by −1.39 and −0.80 points, respectively.',9.5)
    end()

    start(3,'03    /    MONITORING','When does adaptive inspection help?')
    txt(.085,.151,'Negative differences favor targeting owners with high previously inspected gains. With one\nslot, targeting reduced simulated unrecovered gain in both years. With two or three slots,\nuniform selection did better. Each point compares the same price path and random draws.',10)
    monitor(fig.add_axes([.21,.588,.68,.18]))
    txt(.085,.48,'Identification and deterrence are different objectives',12,TEAL,True)
    txt(.085,.514,'At 125 MW, a fixed lottery covering all retained rate pairs requires three slots to keep the\nprofit decision identifiable at all higher inspection probabilities and four to deter every strict\nprofit. With a uniform 10% risk and random rival reports, only 0.0295% and 0.0093% of modeled\nowner-windows have an ambiguous decision. The worst case is rare under this distribution.',9.7)
    txt(.085,.62,'How to interpret the simulation',12,TEAL,True)
    txt(.085,.655,'We retain 2,392 and 2,421 chronological UTC blocks with positive matched payments in all four\nhalf-hours. Hourly cash divided by volume supplies a common rate to the model. Energy margins\nare £50 and −£15/MWh and the assumed fine is £1,200. The model retains proportional allocation,\nsynthetic capability, continued exploration and simulated audits. The monitor uses uniform draws\n20% of the time and otherwise ranks owners by past inspected gains. Exposure sums uninspected\npositive unilateral gains. It does not measure system cost. Intervals condition on the two fixed paths.',9.5)
    txt(.085,.799,'Data and references   /   clickable links',10,TEAL,True)
    for j,(label,url) in enumerate([
        ('Scottish Elexon extract  •  ConnorLava42, indicative cashflows and bid volumes',
         'https://github.com/ConnorLava42/scottish-wind-curtailment/tree/9457402e6295f9a27a8ffa2eca2d4024f6b8af8d'),
        ('NESO  •  Wind BOA Volumes, cross-checked using the CSV mirror identified in the README',
         'https://www.neso.energy/data-portal/wind-bmu-boa-volumes'),
        ('Ofgem  •  Scottish wind constraint payments and the transmission constraint licence condition',
         'https://www.ofgem.gov.uk/press-release/ofgem-action-delivers-ps3314-million-back-energy-consumers'),
        ('Intini & Waterson (2023)  •  Strategic behaviour by wind generators, a separate 2018–19 study',
         'https://doi.org/10.1016/j.ijindorg.2023.102947')]):
        txt(.085,.83+.023*j,label,8.7,BLUE,url=url)
    end()
