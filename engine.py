import math
MODELS=(196,236,276,316,356,396)
SUPPORTS=("Simplesmente apoiada","Bi-encastrada","Consola")
def calculate(model,L,g,q,K=1500,p=200,be=None,kmod=.8,psi=.3,kw=.6,kp=.8,kc=1.6,li=300,lf=250,rj=0,rn=0,support=SUPPORTS[0],s=500):
    if be is None: be=s
    assert support in SUPPORTS
    assert model in MODELS and L>0 and K>0 and p>0 and 0<be<=s and s>(80 if model==196 else 100) and min(g,q,kw,kp,kc,rj,rn)>=0 and kmod>0 and 0<=psi<=1
    L*=1000; h=model-36; b=80 if model==196 else 100; A=be*18; a=(h+18)/2; I=b*h**3/12; Ip=be*18**3/12; E=11500
    vw=b*h/s/1000; vi=h/1000-vw; mass=500*vw+21.6+50*vi; G=g+mass*9.81/1000
    w=(G+q)*s/1000; wqp=(G+psi*q)*s/1000; wd=(1.35*G+1.5*q)*s/1000; j=SUPPORTS.index(support); M=wd*L**2*[1/8,1/12,1/2][j]; V=wd*L*[.5,.5,1][j]; C=L**4*[5/384,1/384,1/8][j]; Le=L*[1,.5,2][j]
    def moment_ratio(t):
        return [4*t*(1-t), -1+6*t*(1-t), -(1-t)**2][j]
    def rig(ew,ea,em,k):
        ga=1/(1+math.pi**2*ea*A*p/(k*Le**2)); return ga,ew*I+2*(em*Ip+ga*ea*A*a*a)
    gs,es=rig(E,7886,8615,K); gu,eu=rig(E,7886,8615,K*2/3); gf,ef=rig(E/(1+kw),7886/(1+kp),8615/(1+kp),K/(1+kc)); base=E*I
    N=gu*7886*A*a*M/eu; flow=gu*7886*A*a*V/eu; n=N/s; nail=flow*p/1000
    def result(ei,eu,ef,advanced):
        d=C*w/ei; final=d+C*wqp*(1/ef-1/ei); stress=E*M*h/2/eu; freq=[math.pi**2,4.730040744**2,1.875104069**2][j]/(2*math.pi)*math.sqrt(ei/1e6/((mass+g*1000/9.81)*s/1000))/(L/1000)**2
        checks={'Flexão GL24h':stress/(24*kmod/1.25),'Deformação instantânea':d/(L/li),'Deformação final':final/(L/lf)}
        if not advanced: checks['Corte (estimativa)']=1.5*V/(b*h)/(3.5*kmod/1.25)
        else:
            ax=N/A; bend=8615*M*18/2/eu
            checks.update({'Tração + flexão (indicativo)':(ax/11.8+bend/21.5)*1.3/kmod,'Compressão + flexão (indicativo)':(ax/19.7+bend/21.5)*1.3/kmod})
            if rj: checks['Junta']=n/rj
            if rn: checks['Prego']=nail/rn
        return dict(EI=ei/1e9,d=d,final=final,stress=stress,freq=freq,checks=checks,util=max(checks.values()))
    return dict(spacing=s,effective_width=be,support=support,critical=["Meio vão","Ambos os encastramentos","Encastramento"][j],axial_diagram=[n*moment_ratio(i/100) for i in range(101)],A=result(base,base,base/(1+kw),False),B=result(es,eu,ef,True),mass=mass,M=M/1e6,V=V/1000,gs=gs,gu=gu,n=n,flow=flow,nail=nail,carbon=(500*vw+21.6)*44/24+73*vi,U=(1-b/s)/(.17+.036/.13+h/1000/.036)+(b/s)/(.17+.036/.13+h/1000/.13))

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


def optimize(span, g, q, *, support=SUPPORTS[0], include_vibration=False, fmin=8., dmax=1.5, force=1., mass_fraction=0., transverse=0., **kwargs):
    """Enumerate catalogue; never imply structural approval."""
    rows=[]
    for m in MODELS:
        x=calculate(m,span,g,q,support=support,**kwargs)
        for key in ('A','B'):
            z=x[key]; checks=dict(z['checks'])
            v=vibration(z['EI'],span,support,x['mass']+(g+mass_fraction*q)*1000/9.81,width=x['spacing']/1000,force=force,fmin=fmin,dmax=dmax,transverse=transverse) if include_vibration else None
            if include_vibration: checks.update({'Frequência':v['frequency_ratio'],'Flexibilidade':v['compliance_ratio']})
            pending=['Verificações locais do contraplacado fora do âmbito','Estabilidade e restantes ligações','Validação normativa']
            if include_vibration: pending.append('Conforto vibratório completo')
            if key=='B':
                pending.append('Corte da secção composta')
                if not kwargs.get('rj',0): pending.append('Resistência da junta')
                if not kwargs.get('rn',0): pending.append('Resistência do prego')
                if support==SUPPORTS[1]: pending.append('Método γ bi-encastrado')
            if support!=SUPPORTS[0]: pending.append('Ligações de encastramento')
            governing=max(checks,key=checks.get)
            rows.append(dict(model=m,key=key,util=checks[governing],governing=governing,eligible=checks[governing]<=1,pending=pending,mass=x['mass'],frequency=v['freq'] if v else None,compliance=v['compliance'] if v else None))
    return rows

