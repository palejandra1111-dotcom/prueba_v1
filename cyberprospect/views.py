import io
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from design_system import hero,chart
from engine import demo,PRODUCTS,KEYS,QUESTIONS
REGIONS=['Madrid','Cataluña','Andalucía','Comunidad Valenciana','País Vasco','Galicia']
SECTORS=['Industria','Comercio','Servicios','Logística']
def sample():
    rows=[]
    for i in range(24):
        d=f'empresa-{i+1:02}.example'; s=demo(d)
        rows.append(dict(nombre=f'Empresa Demo {i+1:02}',dominio=d,sector=SECTORS[i%4],ccaa=REGIONS[i%6],num_empleados=250+i*2,**s))
    return pd.DataFrame(rows)
def home():
    hero()
    for c,(label,val) in zip(st.columns(4),[('Universo sintético documentado','5.000'),('EDA entrenamiento','4.300'),('Segmento objetivo','250–300'),('Familias de producto','4')]): c.metric(label,val)
    st.caption('Referencia documental 0.1.2; no son registros cargados en esta demo. Prueba final: 700 reservadas.')
    st.page_link('views.py',label='') if False else None
    st.write('Para comenzar, selecciona Analizar empresa o Explorar leads en el menú superior.')
    if st.session_state.mode=='Demostración': st.dataframe(sample().nlargest(5,'y_lead_score')[['nombre','sector','ccaa','y_lead_score']],hide_index=True)
def analyze():
    st.title('Analizar empresa')
    if st.session_state.mode!='Demostración': st.warning('No se dispone de modelos validados ni enriquecimiento DNS integrado.'); return
    step=st.session_state.step
    st.caption(f'Paso {step} de 4 · Entrada / Revisión / Predicción / Resultados')
    if step==1:
        method=st.radio('Origen',['Dominio','Manual','Documentos'],horizontal=True)
        raw={}
        if method=='Documentos':
            f=st.file_uploader('CSV, XLSX o PDF de una empresa',type=['csv','xlsx','pdf'])
            if f:
                try:
                    if f.name.lower().endswith('.pdf'):
                        from pypdf import PdfReader
                        st.text_area('Texto extraído (revisión manual)', '\n'.join(p.extract_text() or '' for p in PdfReader(f).pages)[:15000],height=160)
                    else:
                        df=pd.read_csv(f) if f.name.lower().endswith('.csv') else pd.read_excel(f)
                        st.dataframe(df.head(10)); raw=df.iloc[st.number_input('Fila a analizar',0,len(df)-1,0)].dropna().to_dict()
                except Exception as e: st.error(f'No se pudo leer el documento: {e}')
        domain=st.text_input('Dominio',str(raw.get('dominio','')))
        name=st.text_input('Nombre',str(raw.get('nombre','')))
        sector=st.text_input('Sector',str(raw.get('sector','')))
        region=st.text_input('Comunidad autónoma',str(raw.get('ccaa','')))
        employees=st.text_input('Empleados (vacío = desconocido)',str(raw.get('num_empleados','')))
        if st.button('Revisar datos',type='primary'):
            if not domain.strip(): st.error('Introduce un dominio.'); return
            st.session_state.draft=dict(dominio=domain.strip().lower(),nombre=name,sector=sector,ccaa=region,num_empleados=employees,origen=method)
            st.session_state.step=2; st.rerun()
    elif step==2:
        d=st.session_state.draft
        for k in ['dominio','nombre','sector','ccaa','num_empleados']: d[k]=st.text_input(k,d[k])
        st.caption('Datos aportados por el usuario o documento. DNS, Windows y cobertura interna: desconocidos. No se realizan consultas DNS.')
        if st.button('Confirmar revisión',type='primary'):
            if not d['dominio'].strip(): st.error('Dominio obligatorio'); return
            if d['num_empleados'] and (not d['num_empleados'].isdigit() or int(d['num_empleados'])<=0): st.error('Plantilla: entero positivo o vacío'); return
            st.session_state.step=3; st.rerun()
    elif step==3:
        st.write('Se generará un escenario ilustrativo determinista a partir del dominio. No utiliza los campos como predictores reales.')
        if st.button('Generar escenario',type='primary'):
            d=st.session_state.draft; st.session_state.result=d|demo(d['dominio']); st.session_state.step=4; st.rerun()
    else: result(st.session_state.result)
    if step>1 and st.button('Volver / nuevo análisis'):
        st.session_state.step=1 if step==4 else step-1; st.rerun()
def result(d):
    st.header(d.get('nombre') or d['dominio']); st.caption('Escenario ficticio · no es probabilidad de compra')
    a,b=st.columns(2)
    with a: chart(go.Figure(go.Indicator(mode='gauge+number',value=d['y_lead_score'],gauge={'axis':{'range':[0,100]},'bar':{'color':'#CADD37'}},title={'text':'Puntuación global'})))
    vals=[d[k] for k in KEYS[1:]]
    with b: chart(go.Figure(go.Scatterpolar(r=vals+[vals[0]],theta=PRODUCTS+[PRODUCTS[0]],fill='toself',line_color='#CADD37')).update_polars(radialaxis_range=[0,100]))
    st.metric('Compatibilidad de escenario',f"{d[KEYS[0]]}/100")
    for i in sorted(range(4),key=lambda i:vals[i],reverse=True):
        st.write(f'**{PRODUCTS[i]} — {vals[i]}/100**'); st.progress(vals[i]/100)
        with st.expander('Justificación y cualificación'):
            st.write('Prioridad relativa según puntuación ilustrativa. No acredita una carencia.'); st.write(QUESTIONS[i][0]); st.write(QUESTIONS[i][1])
    if st.button('Guardar empresa'):
        st.session_state.crm.setdefault(d['dominio'],dict(d,notas='',lista='',favorito=False,estado='Por contactar')); st.success('Guardada en esta sesión')
    st.download_button('Exportar ficha CSV',pd.DataFrame([d]).to_csv(index=False),'ficha_demo.csv')
def leads():
    st.title('Explorar leads')
    if st.session_state.mode!='Demostración': st.info('Sin catálogo real integrado.'); return
    df=sample(); a,b=st.columns(2); sectors=a.multiselect('Sector',SECTORS); regions=b.multiselect('Comunidad',REGIONS); minimum=st.slider('Puntuación mínima',0,100,0)
    df=df[df.y_lead_score>=minimum]; df=df[df.sector.isin(sectors)] if sectors else df; df=df[df.ccaa.isin(regions)] if regions else df
    df=df.sort_values('y_lead_score',ascending=False); st.dataframe(df,hide_index=True); st.download_button('Exportar ranking',df.to_csv(index=False),'ranking_demo.csv')
    if len(df):
        d=df.loc[df.dominio==st.selectbox('Seleccionar empresa',df.dominio)].iloc[0].to_dict(); result(d)
def market():
    st.title('Mercado')
    if st.session_state.mode!='Demostración': st.info('Sin datos territoriales reales.'); return
    df=sample(); coords=dict(zip(REGIONS,[(40.42,-3.70),(41.39,2.17),(37.39,-5.99),(39.47,-0.38),(43.26,-2.93),(42.88,-8.54)])); g=df.groupby('ccaa').y_lead_score.mean().reset_index(); g['lat']=g.ccaa.map(lambda x:coords[x][0]); g['lon']=g.ccaa.map(lambda x:coords[x][1]); chart(go.Figure(go.Densitymap(lat=g.lat,lon=g.lon,z=g.y_lead_score,radius=45,colorscale='Viridis',colorbar_title='Media demo')).update_layout(map=dict(style='carto-darkmatter',center=dict(lat=40,lon=-3),zoom=4))); st.dataframe(g[['ccaa','y_lead_score']],hide_index=True); st.caption('24 empresas ficticias; puntos representativos regionales, no ubicaciones empresariales ni estimación de mercado.')
def models():
    st.title('Modelos y metodología'); st.write('Cinco puntuaciones individuales y una agregada: media de las cuatro necesidades × compatibilidad / 100.'); st.write('EDA: 4.300 filas de entrenamiento, 4.200 con score; 700 de prueba reservadas. División por perfiles DNS, 86/14 por filas.'); st.write('MX vacío = desconocido; cero = consulta evaluada sin MX. Señales Microsoft no confirman Windows.'); st.warning('No se han incorporado PKL, métricas finales ni contrato de features. La demo usa un hash del dominio, no ML.')
def workspace():
    st.title('Mi espacio'); st.caption('Mini CRM de sesión · exclusivamente escenarios demo · sin persistencia multiusuario')
    if st.session_state.mode!='Demostración': st.info('CRM real no integrado.'); return
    crm=st.session_state.crm
    if not crm: st.info('Guarda una empresa desde su ficha.'); return
    for k,d in list(crm.items()):
        with st.expander(f"{d.get('nombre') or k} · {d['y_lead_score']}/100"):
            d['favorito']=st.checkbox('Favorito',d['favorito'],key=k+'fav'); d['notas']=st.text_area('Notas',d['notas'],key=k+'notes'); d['lista']=st.text_input('Lista',d['lista'],key=k+'list'); states=['Por contactar','Contactada','Cualificación','Cerrada']; d['estado']=st.selectbox('Estado',states,index=states.index(d['estado']),key=k+'state')
            if st.button('Eliminar',key=k+'del'): del crm[k]; st.rerun()
    st.dataframe(pd.DataFrame(crm.values())[['dominio','estado','favorito','lista']],hide_index=True); st.download_button('Exportar CRM',pd.DataFrame(crm.values()).to_csv(index=False),'crm_demo.csv'); st.caption('Campañas: ampliación futura.')
