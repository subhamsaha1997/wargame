"""Half-hour reductions for a system requirement and an optional local minimum."""
import numpy as np


def stack(q,price,need):
    # Most positive bid first, tied bids broken by column (sorted unit name).
    order=np.argsort(price,axis=-1,kind='stable')
    supply=np.take_along_axis(q,order,-1)
    room=np.asarray(need)[...,None]-np.cumsum(supply,axis=-1)+supply
    used=np.clip(room,0,supply)
    return np.take_along_axis(used,np.argsort(order,axis=-1),-1)


def allocate(rule,q,price,north,total,minimum=0):
    if rule=='proportional':
        return q*(np.asarray(total)/np.maximum(1e-15,q.sum(axis=-1)))[...,None]
    forced=np.zeros_like(q)
    if rule=='local':
        forced=stack(q*north,price,np.minimum(minimum,total))
    elif rule!='merit':
        raise ValueError(rule)
    return forced+stack(q-forced,price,total-forced.sum(axis=-1))
