import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':11,'figure.dpi':170})
rng_master=np.random.default_rng(7)

def hat(x): return np.array([[0,-x[2],x[0]],[x[2],0,x[1]],[0,0,0.0]])
def Exp(x):
    v=np.array([x[0],x[1]]); w=x[2]
    if abs(w)<1e-9: Rm=np.eye(2); Vv=v
    else:
        c,s=np.cos(w),np.sin(w); Rm=np.array([[c,-s],[s,c]])
        V=np.array([[s, c-1],[1-c, s]])/w; Vv=V@v
    M=np.eye(3); M[:2,:2]=Rm; M[:2,2]=Vv; return M
def Log(M):
    w=np.arctan2(M[1,0],M[0,0]); v=M[:2,2]
    if abs(w)<1e-9: p=v
    else:
        c,s=np.cos(w),np.sin(w); V=np.array([[s,c-1],[1-c,s]])/w
        p=np.linalg.solve(V,v)
    return np.array([p[0],p[1],w])
def SE2(a,t):
    c,s=np.cos(a),np.sin(a); M=np.eye(3); M[:2,:2]=[[c,-s],[s,c]]; M[:2,2]=t; return M
def m_of(sg,si,l=1.0): return SE2(sg-si,[l*np.cos(sg),l*np.sin(sg)])
def Ad(M):
    Rm=M[:2,:2]; t=M[:2,2]
    A=np.eye(3); A[:2,:2]=Rm; A[0,2]=t[1]; A[1,2]=-t[0]; return A

def run(shapes,tau,seed,compensated=False,Tend=90.0,dt=0.02,Dc=0.1,kappa=2.0):
    rng=np.random.default_rng(seed)
    N=3; edges=[(0,1),(1,2),(2,0)]
    m=[m_of(*s) for s in shapes]; Adm=[Ad(M) for M in m]; Admi=[np.linalg.inv(A) for A in Adm]
    G=np.eye(3); Gh=[np.eye(3) for _ in range(N)]
    bias=[np.array([rng.normal(0,0.004),0,rng.normal(0,0.005)]) for _ in range(N)]
    sig=np.array([0.01,0,0.005])
    steps=int(Tend/dt); per=int(Dc/dt); lag=int(round(tau/Dc))
    buf=[[] for _ in range(N)]  # emitted body-frame states H_j
    zeta_last=[np.zeros(3) for _ in range(N)]
    Dhist=[]; alpha=kappa*Dc
    for k in range(steps):
        t=k*dt; xi=np.array([0.4,0,0.12*np.sin(0.15*t)+0.05])
        G=G@Exp(dt*xi)
        for j in range(N):
            zeta=Admi[j]@xi
            zh=zeta+bias[j]+sig*rng.standard_normal(3)
            zeta_last[j]=zh
            Gh[j]=Gh[j]@Exp(dt*(Adm[j]@zh))
        if k%per==0:
            for j in range(N): buf[j].append(Gh[j]@m[j])      # emit H_j
            idx=len(buf[0])-1-lag
            if idx>=0:
                for (a,b) in edges+[ (b,a) for (a,b) in edges ]:
                    Hst=buf[b][idx]                            # stale H_{j'}
                    if compensated:   # smart protocol: advance with shared load-twist estimate
                        Tt=Hst@Exp(tau*(Admi[b]@(Adm[a]@zeta_last[a])))
                    else:             # body-frame fast-forward with OWN body twist (Thm 7.3 premise)
                        Tt=Hst@Exp(tau*zeta_last[a])
                    r=Log(np.linalg.inv(Gh[a])@(Tt@np.linalg.inv(m[b])))
                    Gh[a]=Gh[a]@Exp(alpha*r)
        if k%per==0 and t>0.7*Tend:
            D=np.mean([np.sum(Log(np.linalg.inv(Gh[i])@Gh[j])**2) for (i,j) in edges])
            Dhist.append(D)
    # gauge-aligned error (sanity): remove mean log-error
    errs=np.array([Log(Gh[j]@np.linalg.inv(G)) for j in range(3)])
    ali=np.linalg.norm(errs-errs.mean(0))
    return np.mean(Dhist), ali

gen=[(0.4,0.3),(0.9,-0.5),(-0.7,0.6)]
sym=[(0.5,0.2)]*3
taus=[0.1,0.2,0.4,0.8,1.6]; seeds=range(6)
res={}
for name,sh,comp in [('generic',gen,False),('symmetric',sym,False),('generic + lag-compensated',gen,True)]:
    M=np.array([[run(sh,t,s,comp)[0] for s in seeds] for t in taus])
    res[name]=(M.mean(1),M.std(1))
    print(name, ["%.2e"%v for v in M.mean(1)])
sl={k:np.polyfit(np.log(taus),np.log(v[0]),1)[0] for k,v in res.items()}
print("fitted slopes:",{k:round(v,2) for k,v in sl.items()})
_,ali=run(gen,0.4,0); print("gauge-aligned residual (generic, tau=0.4):",round(ali,4))

fig,ax=plt.subplots(figsize=(7.2,4.8))
cols={'generic':'#b2182b','symmetric':'#1b7837','generic + lag-compensated':'#2166ac'}
for k,(mu,sd) in res.items():
    ax.errorbar(taus,mu,yerr=sd,fmt='o-',color=cols[k],lw=2,ms=4,capsize=3,
                label=f"{k}  (slope {sl[k]:.2f})")
guide=res['generic'][0][-1]*(np.array(taus)/taus[-1])**2
ax.loglog(taus,guide,'k--',lw=1,label='slope-2 guide')
ax.set_xscale('log'); ax.set_yscale('log')
ax.set_xlabel('latency $\\tau$ (s)'); ax.set_ylabel('steady-state disagreement $D_{ss}$')
ax.set_title('Pilot E3, closed-loop DIEKF-$\\Sigma$ (3 agents, 6 seeds):\nthe $\\tau^2$ floor, its symmetric cancellation, and the compensation ablation')
ax.legend(fontsize=9); ax.grid(alpha=0.25,which='both')
fig.tight_layout(); fig.savefig('/mnt/user-data/outputs/fig7_pilot_e3.png',bbox_inches='tight')
np.savetxt('/mnt/user-data/outputs/pilot_e3_data.csv',
           np.column_stack([taus]+[res[k][0] for k in res]),header='tau,'+','.join(res),delimiter=',')
