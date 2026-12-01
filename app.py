import streamlit as st
import hmac
from pathlib import Path
import pandas as pd
from engine import calculate, MODELS, SUPPORTS, nail_properties, vibration, optimize
st.set_page_config(page_title='EVOIN Engineering',layout='wide')
st.markdown("""<style>
.block-container {max-width: 1100px; padding-top: 2rem;}
[data-testid="stMetric"] {border: 1px solid #a0a0a055; border-radius: 12px; padding: 14px;}
[data-testid="stNumberInput"] input {border-left: 3px solid #438568;}
</style>""", unsafe_allow_html=True)
logo=Path(__file__).with_name('inwood_logo.png')
if logo.exists(): st.image(str(logo),width=190)
else: st.markdown('**INWOOD · SOLUÇÕES DE MADEIRA**')
try: secret=st.secrets['ACCESS_CODE']
except (KeyError,FileNotFoundError): st.error('Configurar ACCESS_CODE nos Secrets.'); st.stop()
if not st.session_state.get('authenticated'):
    code=st.text_input('Código de acesso',type='password')
    if st.button('Entrar'):
        if hmac.compare_digest(code.encode(),str(secret).encode()): st.session_state.authenticated=True; st.rerun()
        else: st.error('Código incorreto')
    st.stop()
st.title('EVOIN Designer Engineering')
st.caption('INWOOD · V1.4 · Uso interno · Pré-dimensionamento não validado')
if st.button('Terminar sessão'): st.session_state.authenticated=False; st.rerun()
st.warning('Carga uniforme; apoios idealizados. Verificações parciais; não constitui aprovação estrutural.')
st.subheader('01 — Configuração e ações')
with st.container(border=True):
    c1,c2=st.columns(2)
    with c1:
        model=st.selectbox('Painel EVOIN',MODELS,index=2)
        L=st.number_input('Vão (m)',.1,20.,5.)
    with c2:
        g=st.number_input('Permanentes adicionais (kN/m²)',0.,value=.5)
        q=st.number_input('Sobrecarga (kN/m²)',0.,value=2.)
    support=st.selectbox('Condição de apoio',SUPPORTS)
    s=st.number_input('Afastamento entre eixos das vigas (mm)',150.,1200.,500.,step=25.,help='Largura tributária de cada viga. Valores diferentes de 500 mm são configurações exploratórias, não validadas.')
    if s!=500: st.warning('Afastamento fora da configuração de referência; verificar flexão local das placas, ligações e distribuição transversal.')
    h=model-36; b=80 if model==196 else 100
    ribs=''.join(f'<rect x="{x}" y="30" width="{120*b/s}" height="90" fill="#b58c5e" stroke="#896541"/>' for x in (20,140,260))
    st.markdown(f'<svg viewBox="0 0 320 155" style="width:100%;max-width:520px;display:block;margin:auto" xmlns="http://www.w3.org/2000/svg"><rect x="20" y="30" width="264" height="90" fill="#d9c9a5"/>{ribs}<rect x="20" y="20" width="264" height="10" fill="#e4c49a"/><rect x="20" y="120" width="264" height="10" fill="#e4c49a"/><text x="150" y="13" text-anchor="middle" fill="currentColor" font-size="10">Contraplacado 18 mm</text><text x="150" y="75" text-anchor="middle" fill="#463b29" font-size="11">GL24h {b} × {h} mm</text><text x="150" y="145" text-anchor="middle" fill="currentColor" font-size="10">Afastamento {s:.0f} mm · Espessura {model} mm</text></svg>',unsafe_allow_html=True)
with st.expander('Parâmetros internos'):
    K=st.number_input('Kser por prego (N/mm)',1.,value=1500.); p=st.number_input('Espaçamento pregos (mm)',1.,value=200.); be_ratio=st.number_input('Fração efetiva da largura tributária',.01,1.,1.,help='Largura efetiva = fração × afastamento; hipótese a validar.'); be=s*be_ratio; km=st.number_input('kmod',.01,value=.8); psi=st.number_input('ψ₂',0.,1.,.3); kw=st.number_input('kdef madeira',0.,value=.6); kp=st.number_input('kdef placas',0.,value=.8); kc=st.number_input('Fluência ligação',0.,value=1.6); li=st.selectbox('Limite instantâneo L/',[200,300,400,500],index=1); lf=st.selectbox('Limite final L/',[150,200,250,300],index=2); rj=st.number_input('Resistência junta (kN/m); 0 = desconhecida',0.,value=0.); rn=st.number_input('Resistência prego (kN); 0 = desconhecida',0.,value=0.)
with st.expander('Dimensionamento automático dos pregos — exploratório', expanded=True):
    auto=st.checkbox('Utilizar cálculo automático de Kser e resistência')
    st.caption('Modelo clássico de Johansen, corte simples, sem efeito de corda. Kser estimado para pregos sem pré-furação. Não validado segundo EN 1995-1-1:2025.')
    c1,c2=st.columns(2)
    with c1:
        dia=st.number_input('Diâmetro eficaz (mm)',1.,value=5.)
        length=st.number_input('Comprimento (mm)',19.,value=65.)
        penetration=st.number_input('Penetração eficaz (mm)',1.,value=47.)
        rho1=st.number_input('Massa volúmica média placa (kg/m³)',1.,value=600.)
        rho2=st.number_input('Massa volúmica média madeira (kg/m³)',1.,value=420.)
    with c2:
        fh1=st.number_input('fh,k placa (MPa) — 0 = desconhecido',0.,value=0.)
        fh2=st.number_input('fh,k madeira (MPa) — 0 = desconhecido',0.,value=0.)
        my=st.number_input('My,Rk prego (Nmm) — 0 = desconhecido',0.,value=0.)
        gm=st.number_input('γM ligação',1.,value=1.3)
    st.caption('Densidades iniciais indicativas; confirmar propriedades e diâmetro eficaz na documentação do produto. Verificar penetração, espaçamentos, bordos, grupo e rotura frágil separadamente.')
    if auto:
        K=(rho1*rho2)**.75*dia**.8/30
        st.metric('Kser estimado (N/mm)',f'{K:.1f}')
        rn=0.
        if penetration>length-18:
            st.error('Penetração superior ao comprimento disponível.'); st.stop()
        if min(fh1,fh2,my)>0:
            nail=nail_properties(dia,18,penetration,rho1,rho2,fh1,fh2,my,km,gm)
            rn=nail['Rd']
            st.metric('Resistência de cálculo por prego (kN)',f'{rn:.3f}')
            st.caption(f'Modo de Johansen condicionante: {nail["mode"]}')
        else: st.warning('Resistência não determinada: introduzir fh,k e My,Rk documentados.')
args=(g,q,K,p,be,km,psi,kw,kp,kc,li,lf,rj,rn); x=calculate(model,L,*args,support=support,s=s)
if support==SUPPORTS[1]: st.warning("Modelo B bi-encastrado: comprimento efetivo L/2 adotado como aproximação exploratória, não validada pelo EC5. Não utilizar para aprovação estrutural.")
if support!=SUPPORTS[0]: st.caption("Encastres ideais: rigidez e resistência das ligações de apoio por verificar.")
st.write(f'Massa: {x["mass"]:.2f} kg/m² · Momento ELU: {x["M"]:.2f} kNm · Corte ELU: {x["V"]:.2f} kN por faixa de {s:.0f} mm')
include_vib=st.checkbox('Verificar vibrações (opcional)',value=False)
vf,vd,vp,vm,vt=8.,1.5,1.,0.,0.
if include_vib:
    with st.expander('Parâmetros de vibrações — pavimentos', expanded=True):
        st.caption('Triagem de conforto por faixa longitudinal. Limites editáveis indicativos, não normativos. Sem distribuição transversal da carga pontual.')
        c1,c2=st.columns(2)
        with c1:
            vf=st.number_input('Frequência mínima indicativa (Hz)',.1,value=8.)
            vd=st.number_input('Flexibilidade máxima indicativa (mm/kN)',.01,value=1.5)
            vp=st.number_input('Carga pontual (kN)',.01,value=1.)
        with c2:
            vm=st.number_input('Fração da sobrecarga na massa dinâmica',0.,1.,0.)
            vt=st.number_input('Rigidez transversal documentada (kNm²/m); 0 = desconhecida',0.,value=0.)
        st.caption('Rigidez transversal apenas informativa; resposta dinâmica 2D, aceleração, amortecimento e impulso não verificados.')
    def vib(z, mass):
        return vibration(z['EI'],L,support,mass+(g+vm*q)*1000/9.81,width=s/1000,force=vp,fmin=vf,dmax=vd,transverse=vt)
    for key in ('A','B'): x[key]['vibration']=vib(x[key],x['mass'])
else:
    for key in ('A','B'): x[key].pop('freq',None)
for key in ('A','B'):
    z=x[key]
    if include_vib: z['checks'].update({'Frequência':z['vibration']['frequency_ratio'],'Flexibilidade':z['vibration']['compliance_ratio']})
    z['util']=max(z['checks'].values())
st.caption('Verificações locais do contraplacado fora do âmbito desta ferramenta.')
st.subheader('02 — Análises estruturais independentes')
tabs=st.tabs(['Modelo A · Sem continuidade','Modelo B · Com continuidade','Comparação'])
for tab,key,title,color in [(tabs[0],'A','Sem continuidade axial entre placas','#526779'),(tabs[1],'B','Com continuidade axial entre placas','#285D49')]:
    with tab:
        st.markdown(f'<div style="background:{color};color:white;padding:16px;border-radius:12px;font-weight:700">MODELO {key} — {title}</div>',unsafe_allow_html=True)
        z=x[key]
        plates=''.join(f'<rect x="{i}" y="20" width="{98 if key=="A" else 100}" height="10" fill="#d9bc95"/><rect x="{i}" y="85" width="{98 if key=="A" else 100}" height="10" fill="#d9bc95"/>' for i in (10,110,210))
        st.markdown(f'<svg viewBox="0 0 320 110" style="width:100%;max-width:520px;display:block;margin:auto"><rect x="10" y="30" width="300" height="55" fill="#b58c5e"/>{plates}<text x="160" y="62" text-anchor="middle" fill="#fff" font-size="12">GL24h</text></svg>',unsafe_allow_html=True)
        st.caption('Colaboração longitudinal desprezada' if key=='A' else 'Interação parcial pelo método γ; continuidade axial assumida')
        with st.container(border=True):
            st.metric('Rigidez ELS (kNm²)',f'{z["EI"]:.2f}')
            st.subheader('Estados limites últimos')
            st.metric('Tensão de flexão GL24h (MPa)',f'{z["stress"]:.2f}')
            for name,u in z['checks'].items():
                if 'Deformação' not in name and name not in ('Frequência','Flexibilidade'):
                    st.write(f'{name}: {u:.1%}'); st.progress(min(1.,u))
                    if u>1: st.error('Limite excedido')
        with st.container(border=True):
            st.subheader('Estados limites de serviço')
            c1,c2=st.columns(2)
            c1.metric('Instantânea (mm)',f'{z["d"]:.2f}'); c2.metric('Final (mm)',f'{z["final"]:.2f}')
            for name,u in z['checks'].items():
                if 'Deformação' in name: st.write(f'{name}: {u:.1%}'); st.progress(min(1.,u))
        if include_vib:
            with st.container(border=True):
                st.subheader('Vibrações — triagem indicativa')
                v=z['vibration']; c1,c2=st.columns(2)
                c1.metric('Frequência fundamental (Hz)',f'{v["freq"]:.2f}')
                c2.metric('Flexibilidade pontual (mm/kN)',f'{v["compliance"]:.3f}')
                st.write(f'Deformação sob {vp:.2f} kN: {v["point_deflection"]:.3f} mm · {v["position"]}')
                st.write(f'Rigidez longitudinal por metro: {v["longitudinal"]:.2f} kNm²/m')
                for name,ratio in [('Frequência mínima',v['frequency_ratio']),('Flexibilidade máxima',v['compliance_ratio'])]:
                    st.write(f'{name}: {ratio:.1%}'); st.progress(min(1.,ratio))
                if v['screening_ok']: st.info('Critérios indicativos satisfeitos; conforto não validado.')
                else: st.warning('Critério indicativo excedido.')
                if vt: st.caption(f'Rigidez transversal informada: {vt:.2f} kNm²/m (não utilizada no modelo 1D).')
                else: st.caption('Rigidez transversal desconhecida.')

        if key=='B':
            with st.container(border=True):
                st.subheader('Juntas e interfaces')
                st.write(f'γ ELS: {x["gs"]:.4f} | γ ELU: {x["gu"]:.4f}')
                st.metric('Resistência axial máxima da junta — por face (kN/m)',f'{x["n"]:.2f}')
                st.caption(f'Secção crítica: {x["critical"]}. Dimensionamento automático para o máximo momento ELU.')
                xx=[L*i/100 for i in range(101)]; yy=x['axial_diagram']
                st.line_chart(pd.DataFrame({'Posição (m)':xx,'Face inferior':yy,'Face superior':[-v for v in yy]}),x='Posição (m)',y=['Face inferior','Face superior'])
                st.caption('Esforço axial por face (kN/m); tração positiva.')
                st.metric('Fluxo de corte máximo junto ao apoio crítico (kN/m por interface)',f'{x["flow"]:.2f}')
                st.metric('Força de corte máxima por prego junto ao apoio crítico (kN)',f'{x["nail"]:.3f}')
                if not rj or not rn: st.warning('Capacidade de juntas ou pregos por determinar.')
                st.caption('Corte da secção composta e estabilidade ainda não verificados.')
        else: st.info('Sem exigência de continuidade axial no modelo global; restantes funções das ligações por verificar.')
with tabs[2]:
    st.metric('Ganho de rigidez',f'{(x["B"]["EI"]/x["A"]["EI"]-1)*100:.1f}%')
    for field,label in [('EI','Rigidez (kNm²)'),('d','Deformação instantânea (mm)'),('final','Deformação final (mm)'),('stress','Tensão madeira (MPa)')]:
        st.write(label)
        st.bar_chart(pd.DataFrame({'Modelo A':[x['A'][field]],'Modelo B':[x['B'][field]]}),horizontal=True)
    if include_vib: st.dataframe([{'Modelo':key,'Frequência dinâmica (Hz)':round(x[key]['vibration']['freq'],2),'Flexibilidade (mm/kN)':round(x[key]['vibration']['compliance'],3)} for key in ('A','B')],hide_index=True)
st.header('03 — Otimização automática do catálogo')
st.caption('Objetivo: menor espessura que satisfaça todas as verificações calculadas. Capacidades desconhecidas não são consideradas satisfeitas. Nenhuma seleção constitui aprovação estrutural.')
rows=optimize(L,g,q,support=support,s=s,include_vibration=include_vib,fmin=vf,dmax=vd,force=vp,mass_fraction=vm,transverse=vt,K=K,p=p,be=be,kmod=km,psi=psi,kw=kw,kp=kp,kc=kc,li=li,lf=lf,rj=rj,rn=rn)
for key in ('A','B'):
    with st.container(border=True):
        st.subheader(f'Modelo {key} — Seleção preliminar')
        subset=[r for r in rows if r['key']==key]
        best=next((r for r in subset if r['eligible']),None)
        if best:
            st.metric('Menor espessura candidata',f'EVOIN {best["model"]}')
            st.write(f'Critério condicionante: {best["governing"]} · {best["util"]:.1%}')
            st.warning('Verificações pendentes: '+ '; '.join(best['pending']))
        else: st.error('Nenhum painel satisfaz todos os critérios calculados.')
        st.dataframe([{'EVOIN':r['model'],'Utilização':f'{r["util"]:.1%}','Condicionante':r['governing'],'Resultado':'Candidato preliminar' if r['eligible'] else 'Excede limite'} for r in subset],hide_index=True)
        st.bar_chart(pd.DataFrame({'Painel':[str(r['model']) for r in subset],'Utilização (%)':[100*r['util'] for r in subset]}),x='Painel',y='Utilização (%)')
a=next((r for r in rows if r['key']=='A' and r['eligible']),None)
best_b=next((r for r in rows if r['key']=='B' and r['eligible']),None)
if a and best_b:
    st.metric('Diferença de espessura A − B (mm)',a['model']-best_b['model'])
    st.metric('Diferença de massa A − B (kg/m²)',f'{a["mass"]-best_b["mass"]:.2f}')
st.header('Térmica e carbono'); st.write(f'U estimado: {x["U"]:.3f} W/(m²·K) | CO₂ armazenado estimado: {x["carbon"]:.2f} kg/m²')
st.download_button('Exportar resultados (JSON)',__import__('json').dumps({'painel':model,'vao':L,'afastamento_mm':s,'largura_efetiva_mm':be,'apoio':support,'G_adicional':g,'Q':q,'resultados':x,'otimizacao':rows,'inclui_vibracoes':include_vib,'estado':'preliminar'},indent=2),'evoin_resultados.json','application/json')
