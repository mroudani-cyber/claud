"""A thread between two pins, and a sheet that hangs from one.  Closed forms, so any frame can be drawn on its own.
u = seconds since the last pull"""
import math,numpy as np
def ring(u,f,d):
    """a spring let go at u=0: 1 → 0, past it, and back"""
    return 1. if u<=0 else math.exp(-d*u)*math.cos(2*math.pi*f*u)
def shape(P,Q,ev,sag0=.10,sag=.018,n=40,L=None):
    """points of the thread from P to Q (2-D, y down).  ev = [(seconds since, strength)…]: the first pulls it tight, the others only shake it"""
    P,Q=np.asarray(P,float),np.asarray(Q,float);D=Q-P;L=L or float(np.hypot(*D));u=np.linspace(0,1,n);X=P+D*u[:,None];N=np.array([-D[1],D[0]])/max(1e-9,np.hypot(*D));N=N if N[1]>0 else -N
    f=2.6*(1.+.25*((L*7919)%1.-.5));s=sag0
    if ev and ev[0][0]>0: s=sag+(sag0-sag)*ring(ev[0][0],f,2.6)
    X[:,1]+=s*L*4*u*(1-u)
    for t,a in ev:
        if t<=0: continue
        for k,(am,fm,dm) in enumerate(((.0,1,2.4),(.040,2,3.1),(.022,3,4.2),(.012,5,6.0)),1):        # the whole length swings, the waves in it run out sooner
            if am: X+=N*(a*am*L*np.sin(k*math.pi*u)*math.exp(-dm*t)*math.sin(2*math.pi*f*fm*t))[:,None]
        if (t,a)!=ev[0]: X+=N*(a*.05*L*np.sin(math.pi*u)*math.exp(-2.4*t)*math.sin(2*math.pi*f*t))[:,None]
    return X
def swing(ev,a=7.,f=1.15,d=1.5):
    """degrees a sheet hangs out of the vertical, after each push"""
    return sum(k*a*math.exp(-d*t)*math.sin(2*math.pi*f*t) for t,k in ev if t>0)
