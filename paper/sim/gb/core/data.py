from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def save(path, frame, notes):
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open("w") as out:
        for line in notes:
            print("#",line,file=out)
        print("#",*frame.columns,file=out)
        frame.to_csv(out,sep=" ",header=False,index=False,float_format="%.12g")


def read(path):
    with path.open() as stream:
        for line in stream:
            if not line.startswith("#"):
                break
            names=line[1:].split()
    return pd.read_csv(path,sep=r"\s+",comment="#",names=names)


def rates(year):
    data=read(ROOT/"data"/"rates.dat")
    return data[data.year==year][["gbp_mwh_1","gbp_mwh_2"]].to_numpy()


def annual():
    d=read(ROOT/"results"/"113-payments.dat")
    return d[d.group=="matched"].set_index("year").gbp_mwh.to_dict()
