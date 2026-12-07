import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
from common import setup, output
from economics import beta
import numpy as np

a=setup('Finite audit budget under a fixed policy')
rows=[]; alpha=.05; mu=1.; alarm=beta(mu)
for audit_probability in (.1,.3,.6,1.):
    for violation_probability in (0.,.1,.3,.6):
        monthly=[]
        for run in range(a.runs):
            budget=max(1,int(.1*a.windows)); used=detected=violations=0
            for _ in range(a.windows):
                violation=a.rng.random()<violation_probability
                violations+=violation
                flagged=a.rng.random()<(alarm if violation else alpha)
                if flagged and used<budget and a.rng.random()<audit_probability:
                    used+=1
                    detected+=violation
            monthly.append((violations,used,detected))
        sample=np.array(monthly)
        rows.append((audit_probability,violation_probability,*sample.mean(axis=0),sample[:,2].std(ddof=1)/np.sqrt(a.runs) if a.runs>1 else np.nan,budget))
output(a,'Fixed-policy finite-budget inspection simulation',['audit-probability','violation-probability','mean-violations','mean-audits','mean-detections','detection-count-se','monthly-budget'],rows,['Simplified fixed policy with independent violations; audits consume budget and simulation continues after detection.', 'This does not solve Appendix C dynamic equilibrium or its terminal-removal model.'])
