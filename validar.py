"""Solução independente por séries de Fourier: faixa simplesmente apoiada, ELS instantâneo."""
import math

def referencia(model=276,L=5,g=.5,q=2,K=1500,p=200,s=500,be=None,termos=101):
    l=L*1000; h=model-36; b=80 if model==196 else 100
    A=(be or s)*18; a=(h+18)/2
    D=11500*b*h**3/12+2*8615*(be or s)*18**3/12
    EA=7886*A; k=K/p
    massa=21.6+h/1000*(50+450*b/s)
    w=(g+q+massa*9.81/1000)*s/1000
    flecha=0.; axial=0.
    for n in range(1,termos+1,2):
        z=n*math.pi/l; carga=4*w/(n*math.pi)
        # Equilíbrio modal de deslocamento axial e transversal, sem usar gamma.
        W=carga/(D*z**4+2*k*a*a*z*z-2*(k*a*z)**2/(EA*z*z+k))
        U=k*a*z*W/(EA*z*z+k)
        sinal=math.sin(n*math.pi/2)
        flecha+=W*sinal; axial+=EA*z*U*sinal
    return flecha,axial

if __name__=='__main__':
    from engine import calculate
    print('Painel | vão (m) | afastamento (mm) | Kser | gamma (mm) | Fourier (mm) | desvio (%)')
    for m in (196,276,396):
        for L in (3,5,8):
            for s in (400,600):
                for K in (500,1500,5000):
                    d=calculate(m,L,.5,2,K=K,s=s)['B']['d']; r,_=referencia(m,L,K=K,s=s)
                    print(f'{m} | {L} | {s} | {K} | {d:.5f} | {r:.5f} | {(d/r-1)*100:.3f}')
