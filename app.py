import streamlit as st
import hmac
from engine import calculate, MODELS
st.set_page_config(page_title='EVOIN Engineering',layout='centered')
try: secret=st.secrets['ACCESS_CODE']
except (KeyError,FileNotFoundError): st.error('Configurar ACCESS_CODE nos Secrets.'); st.stop()
if not st.session_state.get('authenticated'):
    code=st.text_input('Código de acesso',type='password')
    if st.button('Entrar'):
        if hmac.compare_digest(code.encode(),str(secret).encode()): st.session_state.authenticated=True; st.rerun()
        else: st.error('Código incorreto')
    st.stop()
st.title('EVOIN Designer Engineering')
st.caption('INWOOD · V0.5 · Uso interno · Pré-dimensionamento não validado')
if st.button('Terminar sessão'): st.session_state.authenticated=False; st.rerun()
st.warning('Modelo simplesmente apoiado, carga uniforme. Verificações parciais; não constitui aprovação estrutural.')
model=st.selectbox('Painel EVOIN',MODELS,index=2); L=st.number_input('Vão (m)',.1,20.,5.); g=st.number_input('Permanentes adicionais (kN/m²)',0.,value=.5); q=st.number_input('Sobrecarga (kN/m²)',0.,value=2.)
with st.expander('Parâmetros internos'):
    K=st.number_input('Kser por prego (N/mm)',1.,value=1500.); p=st.number_input('Espaçamento pregos (mm)',1.,value=200.); be=st.number_input('Largura efetiva (mm)',1.,500.,500.); km=st.number_input('kmod',.01,value=.8); psi=st.number_input('ψ₂',0.,1.,.3); kw=st.number_input('kdef madeira',0.,value=.6); kp=st.number_input('kdef placas',0.,value=.8); kc=st.number_input('Fluência ligação',0.,value=1.6); li=st.selectbox('Limite instantâneo L/',[200,300,400,500],index=1); lf=st.selectbox('Limite final L/',[150,200,250,300],index=2); rj=st.number_input('Resistência junta (kN/m); 0 = desconhecida',0.,value=0.); rn=st.number_input('Resistência prego (kN); 0 = desconhecida',0.,value=0.)
args=(g,q,K,p,be,km,psi,kw,kp,kc,li,lf,rj,rn); x=calculate(model,L,*args)
st.write(f'Massa: {x["mass"]:.2f} kg/m² · Momento ELU: {x["M"]:.2f} kNm · Corte ELU: {x["V"]:.2f} kN por faixa de 500 mm')
for key,title in [('A','Modelo A — Sem continuidade axial'),('B','Modelo B — Com continuidade axial')]:
    st.header(title); z=x[key]; st.metric('Rigidez ELS (kNm²)',f'{z["EI"]:.2f}'); st.write(f'Deformação instantânea: {z["d"]:.2f} mm | Final: {z["final"]:.2f} mm'); st.write(f'Tensão madeira: {z["stress"]:.2f} MPa | Frequência estimada: {z["freq"]:.2f} Hz')
    for name,u in z['checks'].items(): st.write(f'{name}: {u:.1%}'); st.progress(min(1.,u))
    if key=='B':
        st.write(f'γ ELS: {x["gs"]:.4f} | γ ELU: {x["gu"]:.4f}'); st.metric('Resistência axial máxima por face (kN/m de junta)',f'{x["n"]:.2f}'); pos=st.slider('Posição da junta (% do vão)',0,100,50)/100; st.write(f'Na posição: {x["n"]*4*pos*(1-pos):.2f} kN/m'); st.write(f'Fluxo de corte: {x["flow"]:.2f} kN/m por interface | Força por prego: {x["nail"]:.3f} kN'); st.line_chart([x['n']*4*i/100*(1-i/100) for i in range(101)]); st.caption('Eixo horizontal: posição em % do vão. Magnitude axial por face.')
        if not rj or not rn: st.warning('Capacidade de juntas ou pregos por determinar.')
        st.caption('Corte da secção composta e estabilidade ainda não verificados.')
st.header('Comparação do catálogo'); st.dataframe([{'EVOIN':m,'A — utilização parcial':f'{z["A"]["util"]:.1%}','B — utilização parcial':f'{z["B"]["util"]:.1%}'} for m in MODELS for z in [calculate(m,L,*args)]],hide_index=True)
st.header('Térmica e carbono'); st.write(f'U estimado: {x["U"]:.3f} W/(m²·K) | CO₂ armazenado estimado: {x["carbon"]:.2f} kg/m²')
st.download_button('Exportar resultados (JSON)',__import__('json').dumps({'painel':model,'vao':L,'G_adicional':g,'Q':q,'resultados':x,'estado':'preliminar'},indent=2),'evoin_resultados.json','application/json')
