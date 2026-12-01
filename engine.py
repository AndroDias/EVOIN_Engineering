import math
MODELS=(196,236,276,316,356,396)
SUPPORTS=("Simplesmente apoiada","Bi-encastrada","Consola")
DURACOES=('Permanente','Longa duração','Média duração','Curta duração','Instantânea')
def coeficientes(classe, duracao, tipo_placa, reparticao=False):
    if classe not in (1,2,3) or tipo_placa not in (1,2,3) or tipo_placa<classe:
        raise ValueError('Classe de serviço incompatível com o contraplacado')
    km=(.6,.7,.8,.9,1.1) if classe<3 else (.55,.6,.7,.8,1.)
    return dict(kmod=km[DURACOES.index(duracao)],kw=(.6,.8,2.)[classe-1],kp=(.8,1.,2.5)[classe-1],ksys=1.1 if reparticao else 1.,gamma_gl=1.25,gamma_pw=1.2,gamma_r=1.3)

def calculate(model,L,g,q,K=1500,p=200,be=None,kmod=.8,psi=.3,kw=.6,kp=.8,kc=None,li=300,lf=250,rj=0,rn=0,support=SUPPORTS[0],s=500,ksys=1.,gamma_gl=1.25,gamma_pw=1.2, gamma_g=1.35, gamma_q=1.5, psi0=.7, psi1=.5):
    if be is None: be=s
    if kc is None: kc=2*math.sqrt(kw*kp)
    assert support in SUPPORTS
    assert model in MODELS and L>0 and K>0 and p>0 and 0<be<=s and s>(80 if model==196 else 100) and min(g,q,kw,kp,kc,rj,rn)>=0 and kmod>0 and 0<=psi<=1
    L*=1000; h=model-36; b=80 if model==196 else 100; A=be*18; a=(h+18)/2; I=b*h**3/12; Ip=be*18**3/12; E=11500
    vw=b*h/s/1000; vi=h/1000-vw; mass=500*vw+21.6+50*vi; G=g+mass*9.81/1000
    w=(G+q)*s/1000; wqp=(G+psi*q)*s/1000; wd=(gamma_g*G+gamma_q*q)*s/1000; j=SUPPORTS.index(support); M=wd*L**2*[1/8,1/12,1/2][j]; V=wd*L*[.5,.5,1][j]; C=L**4*[5/384,1/384,1/8][j]; Le=L*[1,.5,2][j]
    def moment_ratio(t):
        return [4*t*(1-t), -1+6*t*(1-t), -(1-t)**2][j]
    def rig(ew,ea,em,k):
        ga=1/(1+math.pi**2*ea*A*p/(k*Le**2)); return ga,ew*I+2*(em*Ip+ga*ea*A*a*a)
    gs,es=rig(E,7886,8615,K); gu,eu=rig(E,7886,8615,K*2/3); gf,ef=rig(E/(1+kw),7886/(1+kp),8615/(1+kp),K/(1+kc)); base=E*I
    # 4.4.2(3): initial/final ULS envelope for different creep behaviour.
    gfu,efu=rig(E/(1+kw),7886/(1+kp),8615/(1+kp),K/(1+kc)/1.5)
    frac=(gamma_g*G+gamma_q*psi*q)/(gamma_g*G+gamma_q*q)
    def envelope(initial,longterm): return max(initial,(1-frac)*initial+frac*longterm)
    axial=envelope(gu*7886*A*a/eu,gfu*7886/(1+kp)*A*a/efu)
    N=axial*M; flow=axial*V; n=N/s; nail=flow*p/1000
    # 5.3(2): conservative kh=1 for h <= 600 mm; 8.30, kvar=1 assumed.
    kv=min(2.75/3.5,1.)
    shear_rd=kv*3.5*kmod*ksys/gamma_gl
    def result(ei,eu,ef,advanced):
        d=C*w/ei; final=d+C*wqp*(1/ef-1/ei); stress=E*M*h/2/eu; freq=[math.pi**2,4.730040744**2,1.875104069**2][j]/(2*math.pi)*math.sqrt(ei/1e6/((mass+g*1000/9.81)*s/1000))/(L/1000)**2
        if advanced: stress=M*h/2*envelope(E/eu,E/(1+kw)/efu)
        checks={'Flexão GL24h':stress/(24*kmod*ksys/gamma_gl),'Deformação instantânea':d/(L/li),'Deformação final':final/(L/lf)}
        if not advanced: checks['Corte (estimativa)']=1.5*V/(b*h)/shear_rd
        else:
            ax=N/A; bend=M*18/2*envelope(8615/eu,8615/(1+kp)/efu)
            tau=V/b*envelope((gu*7886*A*a+E*b*h*h/8)/eu,(gfu*7886/(1+kp)*A*a+E/(1+kw)*b*h*h/8)/efu)
            checks['Corte composto (B.93; indicativo)']=tau/shear_rd
            checks.update({'Tração + flexão (indicativo)':(ax/11.8+bend/21.5)*gamma_pw/kmod,'Compressão + flexão (indicativo)':(ax/19.7+bend/21.5)*gamma_pw/kmod})
            if rj: checks['Junta']=n/rj
            if rn: checks['Prego']=nail/rn
        return dict(EI=ei/1e9,d=d,final=final,stress=stress,freq=freq,checks=checks,util=max(checks.values()))
    return dict(diagramas=diagramas(L/1000, j, wd, w, wqp, base, es, base/(1+kw), ef, axial, s, h, be, gu, eu, gfu, efu, kw, kp, frac),combinacoes=combinacoes(G,q,psi0,psi1,psi,gamma_g,gamma_q),spacing=s,effective_width=be,support=support,critical=["Meio vão","Ambos os encastramentos","Encastramento"][j],axial_diagram=[n*moment_ratio(i/100) for i in range(101)],A=result(base,base,base/(1+kw),False),B=result(es,eu,ef,True),mass=mass,M=M/1e6,V=V/1000,gs=gs,gu=gu,kv=kv,kdef_connection=kc,n=n,flow=flow,nail=nail,carbon=(500*vw+21.6)*44/24+73*vi,U=(1-b/s)/(.17+.036/.13+h/1000/.036)+(b/s)/(.17+.036/.13+h/1000/.13))

def nail_properties(d, t1, t2, rho1, rho2, fh1, fh2, my, kmod, gamma=1.3):
    """Exploratory single shear Johansen model, no rope effect; N, mm, MPa."""
    if min(d,t1,t2,rho1,rho2,fh1,fh2,my,kmod,gamma)<=0: raise ValueError('Parâmetros positivos necessários')
    beta=fh2/fh1
    modes=[fh1*t1*d,fh2*t2*d,
        fh1*t1*d/(1+beta)*(math.sqrt(beta+2*beta**2*(1+t2/t1+(t2/t1)**2)+beta**3*(t2/t1)**2)-beta*(1+t2/t1)),
        1.05*fh1*t1*d/(2+beta)*(math.sqrt(2*beta*(1+beta)+4*beta*(2+beta)*my/(fh1*d*t1**2))-beta),
        1.05*fh1*t2*d/(1+2*beta)*(math.sqrt(2*beta**2*(1+beta)+4*beta*(1+2*beta)*my/(fh1*d*t2**2))-beta),
        1.15*math.sqrt(2*beta/(1+beta))*math.sqrt(2*my*fh1*d)]
    return dict(K=(math.sqrt(rho1*rho2)**1.5*d**.8/30), Rk=min(modes)/1000,Rd=min(modes)*kmod/gamma/1000,mode=modes.index(min(modes))+1)


def vibration(ei, span, support, mass_area, width=.5, force=1., fmin=8., dmax=1.5, transverse=0.):
    """Indicative Euler-Bernoulli strip screening, not an EC5 comfort verification.
    EI in kNm², span/width in m, mass in kg/m², force in kN.
    transverse is user-supplied plate rigidity in kNm²/m, informational only.
    """
    if min(ei,span,mass_area,width,force,fmin,dmax)<=0 or transverse<0: raise ValueError('Parâmetros de vibração inválidos')
    j=SUPPORTS.index(support)
    f=[math.pi**2,4.730040744**2,1.875104069**2][j]/(2*math.pi)*math.sqrt(ei*1000/(mass_area*width))/span**2
    d=1000*force*span**3/([48,192,3][j]*ei)
    return dict(freq=f,point_deflection=d,compliance=d/force,frequency_ratio=fmin/f,compliance_ratio=d/force/dmax,longitudinal=ei/width,transverse=transverse,screening_ok=f>=fmin and d/force<=dmax,position=['Meio vão','Meio vão','Extremidade livre'][j])


# Valores indicativos da primeira geração EN 1990/1991; confirmar Anexo Nacional.
CATEGORIAS = {'A — Habitação': (2.,.7,.5,.3), 'B — Escritórios': (3.,.7,.5,.3), 'C1 — Zonas com mesas': (3.,.7,.7,.6), 'D1 — Comércio': (4.,.7,.7,.6), 'E1 — Armazenamento': (7.5,1.,.9,.8)}
def combinacoes(G,Q,psi0,psi1,psi2,gamma_g=1.35,gamma_q=1.5):
    if not 0<=psi2<=psi1<=psi0<=1 or min(G,Q,gamma_g,gamma_q)<0: raise ValueError('Coeficientes de combinação inválidos')
    return {'ELU fundamental (6.10)':gamma_g*G+gamma_q*Q,'ELS característica':G+Q,'ELS frequente':G+psi1*Q,'ELS quase permanente':G+psi2*Q}


def diagramas(L,j,wd,w,wqp,ea,eb,efa,efb,axial,s,h,be,gu,eu,gfu,efu,kw,kp,frac):
    """Diagramas de faixa longitudinal; momento positivo sagente, flecha positiva para baixo."""
    l=L*1000
    out={k:[] for k in ('x','M','V','dA','dB','fA','fB','fluxo','axial')}
    for i in range(101):
        t=i/100
        m=wd*l*l*[t*(1-t)/2,-1/12+t*(1-t)/2,-(1-t)**2/2][j]
        v=wd*l*[.5-t,.5-t,1-t][j]
        shape=l**4*[t*(1-2*t*t+t**3)/24,t*t*(1-t)**2/24,t*t*(6-4*t+t*t)/24][j]
        for k,val in zip(out,(L*t,m/1e6,v/1000,shape*w/ea,shape*w/eb,shape*(w/ea+wqp*(1/efa-1/ea)),shape*(w/eb+wqp*(1/efb-1/eb)),axial*v,axial*m/s)): out[k].append(val)
    # Tensões na secção de máximo momento absoluto, estado inicial ELU.
    m=wd*l*l*[1/8,-1/12,-1/2][j]; a=(h+18)/2
    out['secao']={'z_madeira':[-h/2,h/2],'madeira_A':[-11500*m*z/ea for z in (-h/2,h/2)],'madeira_B':[-11500*m*z/eu for z in (-h/2,h/2)],'z_placa_inf':[-h/2-18,-h/2],'z_placa_sup':[h/2,h/2+18]}
    for nome,centro in [('inf',-a),('sup',a)]:
        out['secao']['placa_'+nome]=[-m/eu*(gu*7886*centro+8615*(z-centro)) for z in out['secao']['z_placa_'+nome]]
    return out
