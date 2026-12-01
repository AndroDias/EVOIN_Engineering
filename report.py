from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

def make_pdf(inputs,x,meta,logo=None):
    buf=BytesIO(); styles=getSampleStyleSheet(); story=[]
    styles["Heading2"].textColor=colors.HexColor("#C65308")
    styles["Title"].textColor=colors.HexColor("#242424")
    def para(t,style='BodyText'): story.append(Paragraph(escape(str(t)),styles[style]))
    def table(rows):
        data=[[Paragraph(escape(str(v)),styles['BodyText']) for v in row] for row in rows]
        tb=Table(data,colWidths=[270,225],repeatRows=1); tb.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce9e1')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),.3,colors.lightgrey),('BOTTOMPADDING',(0,0),(-1,-1),6)])); story.append(tb); story.append(Spacer(1,10))
    if logo and logo.exists():
        im=Image(str(logo)); im._restrictSize(150,50); story.append(im)
    para('INWOOD | EVOIN — Dimensionamento estrutural V2.3','Heading2'); para('Memória de cálculo preliminar','Title'); para('Uso interno — não constitui aprovação estrutural. Validação normativa pendente.')
    table([('Identificação','Dados')]+list(meta.items())); para('01 — Dados de cálculo','Heading2'); table([('Parâmetro','Valor')]+list(inputs.items()))
    para('02 — Hipóteses e propriedades','Heading2'); para('GL24h: E = 11500 MPa; fm,k = 24 MPa. Contraplacado 18 mm por face: E axial = 7886 MPa, E flexão = 8615 MPa; propriedades provisórias. Modelo A: colaboração longitudinal desprezada. Modelo B: interação parcial e continuidade axial assumida. Carga uniforme e apoios ideais.')
    para('Carga linear ELU = (γG G + γQ Q) × largura tributária. G inclui peso próprio. M = qL² × coeficiente de apoio; V = qL × coeficiente de apoio. Rigidez composta pelo método gama (B.84–B.85); corte composto B.93; kv segundo 8.30 (kvar=1 assumido); fluência da ligação segundo 5.2; envolvente ELU inicial/final segundo 4.4.2(3); deformação elástica proporcional a qL⁴/EI.')
    table([('Esforços máximos por faixa','Valor'),('Momento ELU (kNm)',f'{x["M"]:.3f}'),('Corte ELU (kN)',f'{x["V"]:.3f}')])
    if 'combinacoes' in x: table([('Combinação','Carga superficial (kN/m²)')]+[(k,f'{v:.3f}') for k,v in x['combinacoes'].items()]); para('Uma ação variável desfavorável; equação 6.10. Combinação frequente informativa. Valores de categoria e Anexo Nacional por confirmar.')
    for key in ('A','B'):
        z=x[key]; para('03 — Modelo '+key,'Heading2'); para('Critérios calculados: '+('limite excedido' if z['util']>1 else 'dentro dos limites calculados')+'; validação global pendente.'); table([('Resultado','Valor'),('EI (kNm²)',f'{z["EI"]:.2f}'),('Tensão madeira (MPa)',f'{z["stress"]:.2f}'),('Deformação instantânea (mm)',f'{z["d"]:.2f}'),('Deformação final (mm)',f'{z["final"]:.2f}')]+[(n,f'{u:.1%} — '+('Excede limite' if u>1 else 'Dentro do limite calculado')) for n,u in z['checks'].items()]);
        if 'vibration' in z: table([('Vibrações indicativas','Valor'),('Frequência (Hz)',f'{z["vibration"]["freq"]:.2f}'),('Flexibilidade (mm/kN)',f'{z["vibration"]["compliance"]:.3f}')])
    para('04 — Juntas e interfaces (Modelo B)','Heading2'); table([('Parâmetro','Valor'),('Gama ELS / ELU',f'{x["gs"]:.4f} / {x["gu"]:.4f}'),('Secção crítica',x['critical']),('Axial por face (kN/m)',f'{x["n"]:.3f}'),('Fluxo (kN/m)',f'{x["flow"]:.3f}'),('Força por prego (kN)',f'{x["nail"]:.3f}')]); para('05 — Indicadores térmicos e ambientais','Heading2'); table([('Indicador estimado','Valor'),('Massa (kg/m²)',f'{x["mass"]:.2f}'),('U (W/m²K)',f'{x["U"]:.3f}'),('CO2 biogénico armazenado (kg/m²)',f'{x["carbon"]:.2f}')]); para('06 — Limitações','Heading2'); para('Verificações locais do contraplacado fora do âmbito. Estabilidade, restantes ligações e validação normativa pendentes. Capacidades desconhecidas não verificadas. Encastres ideais; comprimento efetivo L/2 no Modelo B bi-encastrado é exploratório. Vibrações, quando ativadas, são triagem 1D sem validação completa de conforto. Indicadores ambientais e térmicos estimativos.')
    if 'diagramas' in x:
        para('07 — Diagramas estruturais','Heading2')
        dg=x['diagramas']
        for titulo,series in [('Momento ELU (kNm)',{'Momento':dg['M']}),('Transverso ELU (kN)',{'Transverso':dg['V']}),('Deformação instantânea (mm)',{'Modelo A':dg['dA'],'Modelo B':dg['dB']}),('Deformação final (mm)',{'Modelo A':dg['fA'],'Modelo B':dg['fB']}),('Fluxo inferior (kN/m)',{'Modelo B':dg['fluxo']})]:
            story.append(Image(BytesIO(grafico(dg['x'],series,titulo)),width=480,height=175))
        story.append(Image(BytesIO(grafico_secao(dg['secao'])),width=480,height=230))
        para('Tensões iniciais ELU; não representam a envolvente de fluência. Tração positiva; flecha positiva para baixo.')
    def footer(c,d): c.setFont('Helvetica',9); c.drawString(48,30,'INWOOD | Pré-dimensionamento'); c.drawRightString(547,30,str(d.page))
    SimpleDocTemplate(buf,pagesize=A4,leftMargin=48,rightMargin=48,topMargin=40,bottomMargin=48).build(story,onFirstPage=footer,onLaterPages=footer); return buf.getvalue()


def _fig():
    from matplotlib.figure import Figure
    return Figure(figsize=(8,3),layout='tight')
def _png(fig):
    b=BytesIO(); fig.savefig(b,format='png',dpi=150); return b.getvalue()
def grafico(x,series,titulo):
    fig=_fig(); ax=fig.subplots()
    for nome,y in series.items(): ax.plot(x,y,label=nome)
    ax.axhline(0,color='gray',linewidth=.7); ax.set(xlabel='Posição (m)',title=titulo); ax.grid(alpha=.2); ax.legend(); return _png(fig)
def grafico_secao(z):
    fig=_fig(); ax=fig.subplots()
    for nome,k,zk in [('Madeira A','madeira_A','z_madeira'),('Madeira B','madeira_B','z_madeira'),('Placa inferior B','placa_inf','z_placa_inf'),('Placa superior B','placa_sup','z_placa_sup')]:
        ax.plot(z[k],z[zk],marker='o',label=nome)
    ax.axvline(0,color='gray',linewidth=.7); ax.set(xlabel='Tensão normal (MPa)',ylabel='Cota vertical (mm)',title='Secção crítica — ELU inicial'); ax.legend(fontsize=8); ax.grid(alpha=.2); return _png(fig)
