import sympy as sp
import numpy as np

# ---------- SE(2) machinery ----------
def SE2(th, x, y):
    c, s = sp.cos(th), sp.sin(th)
    return sp.Matrix([[c,-s,x],[s,c,y],[0,0,1]])

def hat(v):  # xi=(vx,vy,om)
    return sp.Matrix([[0,-v[2],v[0]],[v[2],0,v[1]],[0,0,0]])

def vee(M):
    return sp.Matrix([M[0,2],M[1,2],M[1,0]])

def Ad(g):   # Adjoint on se(2), basis (vx,vy,om), derived by conjugation
    cols=[]
    for e in [sp.Matrix([1,0,0]),sp.Matrix([0,1,0]),sp.Matrix([0,0,1])]:
        cols.append(vee(sp.simplify(g*hat(e)*g.inv())))
    return sp.simplify(sp.Matrix.hstack(*cols))

# ---------- V1/V2: constraint-induced trivialization m(sigma,sigma_i) ----------
th,x,y,l = sp.symbols('theta x y l', real=True, positive=False)
sg,sgi   = sp.symbols('sigma sigma_i', real=True)
sg2,sgi2 = sp.symbols('sigma2 sigma_i2', real=True)

gL = SE2(th,x,y)
def m_of(sig,sigi,ll):  # claimed: g_boat = g_L * m,  m=(R(sig-sigi), ll*(cos sig, sin sig))
    return SE2(sig-sigi, ll*sp.cos(sig), ll*sp.sin(sig))

gb = sp.simplify(gL*m_of(sg,sgi,l))
px,py = gb[0,2], gb[1,2]
# cable length
c1 = sp.simplify((px-x)**2+(py-y)**2 - l**2)
# world cable angle phi = theta+sigma:  (p_b - p_L) = l (cos phi, sin phi)
c2 = sp.simplify(px-x - l*sp.cos(th+sg)); c3 = sp.simplify(py-y - l*sp.sin(th+sg))
# heading: rotation part of gb is R(theta + sigma - sigma_i)
c4 = sp.simplify(gb[0,0]-sp.cos(th+sg-sgi)); c5 = sp.simplify(gb[1,0]-sp.sin(th+sg-sgi))
print("V1 constraint checks (all must be 0):", c1, c2, c3, c4, c5)

# V2: g_i^{-1} g_j independent of g_L
m1, m2 = m_of(sg,sgi,l), m_of(sg2,sgi2,l)
g1, g2 = gL*m1, gL*m2
diff = sp.simplify((g1.inv()*g2) - (m1.inv()*m2))
print("V2 relative pose g_i^-1 g_j - m_i^-1 m_j == 0:", diff == sp.zeros(3,3))

# ---------- V3: Ad formula ----------
a,tx,ty = sp.symbols('alpha t_x t_y', real=True)
Adg = Ad(SE2(a,tx,ty))
print("V3 Ad_{(R(a),t)} =\n", Adg)   # expect [[R, J t],[0,1]] with J=[[0,1],[-1,0]] convention check

# ---------- V4: triangle estimation-sheaf Laplacian: kernel = gauge (dim 3), lambda_2 shape dependence ----------
def Ad_num(alpha, tx_, ty_):
    c,s=np.cos(alpha),np.sin(alpha)
    return np.array([[c,-s, ty_],[s,c,-tx_],[0,0,1.0]])  # from V3 pattern: J t = (ty, -tx)

rng = np.random.default_rng(0)
def sheaf_L(shapes, weights, gauges):
    # ghat_j = a_j^{-1} gL ; restriction rho_j = Ad(ghat_j^{-1}) on the load block
    A=[]
    for (alpha,txy) in gauges:
        # ghat_j^{-1} = gL^{-1} a_j : just use given SE(2) params of ghat_j^{-1}
        A.append(Ad_num(alpha,txy[0],txy[1]))
    E=[(0,1),(1,2),(2,0)]
    D=np.zeros((9,9))
    W=np.zeros((9,9))
    for k,(i,j) in enumerate(E):
        D[3*k:3*k+3,3*i:3*i+3]= A[i]
        D[3*k:3*k+3,3*j:3*j+3]=-A[j]
        W[3*k:3*k+3,3*k:3*k+3]=weights[k]*np.eye(3)
    return D.T@W@D, A

# random gauges (as ghat^{-1} params), generic
gauges=[(rng.uniform(-np.pi,np.pi),rng.uniform(-2,2,2)) for _ in range(3)]
L,A = sheaf_L(None,[1.0,1.0,1.0],gauges)
ev = np.linalg.eigvalsh(L)
print("V4a eigenvalues of L (triangle, generic gauges):", np.round(ev,6))
print("V4a PSD:", (ev>-1e-10).all(), "| dim ker =", int((ev<1e-10).sum()), "(claim 3 = gauge se(2))")
# kernel = {x_j = A_j^{-1} c}: check
c=rng.standard_normal(3); x=np.concatenate([np.linalg.solve(A[j],c) for j in range(3)])
print("V4a ||L x_gauge|| =", np.linalg.norm(L@x), "(claim 0)")

# lambda_2 as function of shape via (i) tension-channel information weights, (ii) Ad geometry
def chan_info(sig,sigi):   # direction-channel Fisher gain ~ cos^2(sig_i) sec^4(sig)  [companion Xi]
    return (np.cos(sigi)**2)/(np.cos(sig)**4+1e-12)
def lam2_of(shapes, fixW=None):
    # gauge of agent j determined (up to global) by its shape through m: use ghat^{-1} ~ m_j (world load frame)
    gs=[]
    for (sig,sigi) in shapes:
        gs.append((sig-sigi, np.array([l0*np.cos(sig), l0*np.sin(sig)])))
    ii=[chan_info(s,si) for (s,si) in shapes]
    E=[(0,1),(1,2),(2,0)]
    w=[2/(1/ii[i]+1/ii[j]) for (i,j) in E] if fixW is None else fixW  # harmonic mean = series information
    L,_=sheaf_L(None,w,gs)
    return np.sort(np.linalg.eigvalsh(L))[3], w
l0=1.0
base=[(0.4,0.3),(0.9,-0.5),(-0.7,0.6)]
lam,_=lam2_of(base); print("V4b lambda_2 at base shapes:", round(lam,6))
for t in [0.0,0.5,1.0,1.3,1.5]:
    sh=[(0.4,0.3),(0.9,t),(-0.7,0.6)]   # drive agent 2 toward broadside sigma_i -> pi/2
    lam,_=lam2_of(sh); print(f"   sigma_i2={t:>4}: lambda_2 = {lam:.6f}")
# Ad-geometry dependence at FIXED weights:
lamA,_=lam2_of(base,fixW=[1,1,1]); lamB,_=lam2_of([(1.4,0.3),(0.9,-0.5),(-0.7,0.6)],fixW=[1,1,1])
print("V4c lambda_2 fixed weights, two shape configs:", round(lamA,6), round(lamB,6), "(distinct => geometric twist matters)")

# ---------- V5: group-commutator (BCH) leading order on se(2) ----------
eps=sp.symbols('varepsilon')
Xa=hat(sp.Matrix(sp.symbols('a1 a2 a3', real=True)))
Yb=hat(sp.Matrix(sp.symbols('b1 b2 b3', real=True)))
def expm_series(M,order=4):
    S=sp.eye(3); T=sp.eye(3)
    for k in range(1,order+1):
        T=T*M/k; S=S+T
    return S
G=sp.expand(expm_series(eps*Xa)*expm_series(eps*Yb)*expm_series(-eps*Xa)*expm_series(-eps*Yb))
Z=G-sp.eye(3)
logG=sp.expand(Z - Z*Z/2 + Z*Z*Z/3)
lead=sp.simplify(sp.expand(logG).applyfunc(lambda e: sp.expand(e).coeff(eps,2)))
print("V5 eps^2 coefficient of log(group commutator) - [X,Y] == 0:",
      sp.simplify(lead-(Xa*Yb-Yb*Xa))==sp.zeros(3,3))

# ---------- V6: conjugated-generator defect: symmetry protection & generic nonvanishing ----------
Aload=hat(sp.Matrix([sp.symbols('v',real=True),0,sp.symbols('eta',real=True)]))  # common load twist
def Cj(sig,sigi):
    Q=Ad(m_of(sig,sigi,sp.Integer(1)))     # conjugation by agent's m
    Ah = sp.Matrix(3,3, lambda i,j: (Q*sp.Matrix([[0,-1,0],[1,0,0],[0,0,0]])*0)[i,j]) # placeholder unused
    # act on vee coords: generator = Q * ad-matrix * Q^{-1}; ad_X on se(2) in vee coords:
    v_,e_=sp.symbols('v eta',real=True)
    adX=sp.Matrix([[0,-e_,0],[e_,0,-v_],[0,0,0]])   # ad_{(v,0,eta)} in basis (vx,vy,om): check below
    return sp.simplify(Q*adX*Q.inv())
# sanity: ad matrix from brackets
v_,e_=sp.symbols('v eta',real=True)
X0=hat(sp.Matrix([v_,0,e_]))
adchk=[]
for e in [sp.Matrix([1,0,0]),sp.Matrix([0,1,0]),sp.Matrix([0,0,1])]:
    adchk.append(vee(X0*hat(e)-hat(e)*X0))
adM=sp.simplify(sp.Matrix.hstack(*adchk))
print("V6 ad_{(v,0,eta)} matrix:\n", adM)
C1=sp.simplify(Ad(m_of(sg,sgi,sp.Integer(1)))*adM*Ad(m_of(sg,sgi,sp.Integer(1))).inv())
C2=sp.simplify(Ad(m_of(sg2,sgi2,sp.Integer(1)))*adM*Ad(m_of(sg2,sgi2,sp.Integer(1))).inv())
comm=sp.simplify(C1*C2-C2*C1)
same=sp.simplify(comm.subs({sg2:sg,sgi2:sgi}))
print("V6 symmetry protection [C_i,C_j]|_{s_i=s_j} == 0:", same==sp.zeros(3,3))
val=comm.subs({sg:0.4,sgi:0.3,sg2:0.9,sgi2:-0.5,v_:1.0,e_:0.2})
print("V6 generic ||[C_i,C_j]|| =", float(sp.Matrix(val).norm()), "(claim > 0)")
