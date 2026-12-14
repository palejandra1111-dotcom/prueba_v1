import io
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
from design_system import heading,chart
from engine import demo,PRODUCTS,KEYS,QUESTIONS
REGIONS=['Andalucía','Aragón','Asturias','Illes Balears','Canarias','Cantabria','Castilla-La Mancha','Castilla y León','Cataluña','Comunidad Valenciana','Extremadura','Galicia','Madrid','Murcia','Navarra','País Vasco','La Rioja','Ceuta','Melilla']
# Catálogo provisional: sustituir por valores únicos del CSV de entrenamiento.
SECTORS=['Industria','Comercio','Servicios','Logística','Educación, Sanidad y Servicios sociales','Construcción','Servicios profesionales','Hostelería']
def choice(label, options, value='', other=False, key=None):
    opts=['Sin confirmar']+options+(['Otro'] if other else [])
    initial=value if value in opts else ('Otro' if value and other else 'Sin confirmar')
    selected=st.selectbox(label,opts,index=opts.index(initial),key=key)
    if selected=='Otro': return st.text_input('Especificar sector',value if value not in opts else '',key=str(key)+'other')
    return '' if selected=='Sin confirmar' else selected

def sample():
    rows=[]
    for i in range(76):
        d=f'empresa-{i+1:02}.example'; scores=demo(d)
        rows.append(dict(nombre=f'Empresa Demo {i+1:02}',dominio=d,sector=SECTORS[i%len(SECTORS)],ccaa=REGIONS[i%len(REGIONS)],num_empleados=250+i%51,**scores))
    return pd.DataFrame(rows)

def seed_crm():
    if st.session_state.get('crm_seeded'): return
    for i,d in enumerate(sample().head(8).to_dict('records')):
        st.session_state.crm[d['dominio']]=dict(d,notas='Confirmar responsable de TI y solución actual.',lista='Prospección inicial',favorito=i<5,estado=(['Por contactar']*4+['Contactada']+['Cualificación']*3)[i])
    st.session_state.crm_seeded=True

def home():
    heading('01 / ESPACIO COMERCIAL','Panel comercial','Consulta tu cartera y prioriza las próximas conversaciones.')
    a,b=st.columns(2)
    if a.button('＋ Analizar empresa',type='primary',use_container_width=True): st.switch_page(st.session_state.pages[1])
    if b.button('Explorar oportunidades',use_container_width=True): st.switch_page(st.session_state.pages[2])
    if st.session_state.mode!='Demostración': st.info('Conecta los modelos y el catálogo para comenzar a trabajar con empresas reales.'); return
    crm=list(st.session_state.crm.values())
    for c,(label,val) in zip(st.columns(4),[('Empresas guardadas',len(crm)),('Por contactar',sum(d['estado']=='Por contactar' for d in crm)),('En cualificación',sum(d['estado']=='Cualificación' for d in crm)),('Favoritos',sum(d['favorito'] for d in crm))]): c.metric(label,val)
    a,b=st.columns(2)
    with a:
        st.subheader('Tu actividad comercial'); states=['Por contactar','Contactada','Cualificación','Cerrada']; chart(go.Figure(go.Bar(x=[sum(d['estado']==x for d in crm) for x in states],y=states,orientation='h',marker_color='#CADD37')))
    with b:
        st.subheader('Oportunidades para explorar'); df=sample(); df['Producto prioritario']=df[KEYS[1:]].idxmax(axis=1).map(dict(zip(KEYS[1:],PRODUCTS))); st.dataframe(df.nlargest(5,'y_lead_score')[['nombre','Producto prioritario','y_lead_score']].rename(columns={'nombre':'Empresa','y_lead_score':'Puntuación'}),hide_index=True)
    st.caption('Actividad de ejemplo y catálogo ficticio, no oportunidades comerciales verificadas.')
def analyze():
    heading('02 / PROSPECCIÓN','Analizar empresa','Conoce las posibles necesidades de tu próximo cliente.')
    if st.session_state.mode!='Demostración': st.warning('No se dispone de modelos validados ni enriquecimiento DNS integrado.'); return
    step=st.session_state.step
    st.caption(f'Paso {step} de 4 · Entrada / Revisión / Predicción / Resultados')
    if step==1:
        previous=st.session_state.pop('back_draft', {})
        methods=['Dominio','Manual','Documentos']
        method=st.radio('Origen',methods,index=methods.index(previous.get('origen','Dominio')),horizontal=True,key='source')
        raw=previous
        source=method
        if method=='Documentos':
            f=st.file_uploader('CSV, XLSX o PDF de una empresa',type=['csv','xlsx','pdf'])
            if f:
                source=f.file_id
                try:
                    if f.name.lower().endswith('.pdf'):
                        from pypdf import PdfReader
                        st.text_area('Texto extraído (revisión manual)', '\n'.join(p.extract_text() or '' for p in PdfReader(f).pages)[:15000],height=160)
                    else:
                        df=pd.read_csv(f) if f.name.lower().endswith('.csv') else pd.read_excel(f)
                        st.dataframe(df.head(10))
                        row=st.number_input('Fila a analizar',0,len(df)-1,0,key=f.file_id)
                        source=f'{source}_{row}'
                        raw=df.iloc[row].dropna().to_dict()
                        count=raw.get('num_empleados')
                        if isinstance(count,float) and count.is_integer():
                            raw['num_empleados']=int(count)
                except Exception as e: st.error(f'No se pudo leer el documento: {e}')
        domain=st.text_input('Dominio',str(raw.get('dominio','')),key=source+'_dominio')
        name=st.text_input('Nombre',str(raw.get('nombre','')),key=source+'_nombre')
        sector=choice('Sector',SECTORS,str(raw.get('sector','')),True,source+'_sector'); st.caption('Sectores provisionales hasta incorporar el catálogo exacto del dataset.')
        region=choice('Comunidad autónoma o ciudad autónoma',REGIONS,str(raw.get('ccaa','')),key=source+'_region')
        employees=st.text_input('Empleados (vacío = desconocido)',str(raw.get('num_empleados','')),key=source+'_num_empleados')
        if st.button('Revisar datos',type='primary'):
            if not domain.strip(): st.error('Introduce un dominio.'); return
            st.session_state.draft=dict(dominio=domain.strip().lower(),nombre=name,sector=sector,ccaa=region,num_empleados=employees,origen=method)
            st.session_state.step=2; st.rerun()
    elif step==2:
        d=st.session_state.draft
        for k,label in [('dominio','Dominio'),('nombre','Nombre'),('num_empleados','Empleados')]: d[k]=st.text_input(label,d[k])
        d['sector']=choice('Sector',SECTORS,d['sector'],True,'review_sector')
        d['ccaa']=choice('Comunidad autónoma o ciudad autónoma',REGIONS,d['ccaa'],key='review_region')
        st.caption('Datos aportados por el usuario o documento. DNS, Windows y cobertura interna: desconocidos. No se realizan consultas DNS.')
        if st.button('Confirmar revisión',type='primary'):
            if not d['dominio'].strip(): st.error('Dominio obligatorio'); return
            if d['num_empleados'] and (not d['num_empleados'].isdigit() or int(d['num_empleados'])<=0): st.error('Plantilla: entero positivo o vacío'); return
            d['dominio']=d['dominio'].strip().lower()
            st.session_state.step=3; st.rerun()
    elif step==3:
        st.write('Se generará un escenario ilustrativo determinista a partir del dominio. No utiliza los campos como predictores reales.')
        if st.button('Generar escenario',type='primary'):
            d=st.session_state.draft; st.session_state.result=d|demo(d['dominio']); st.session_state.step=4; st.rerun()
    else: result(st.session_state.result)
    if step>1 and st.button('Volver / nuevo análisis'):
        if step==2:
            st.session_state.back_draft=st.session_state.draft.copy()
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
            st.write('**Por qué explorarlo:** '+['El correo es una puerta de entrada habitual para amenazas.','Conviene saber si podrían recuperar sus datos de Microsoft 365.','La formación ayuda a prevenir errores y engaños.','Proteger el dominio ayuda a reducir la suplantación.'][i]); st.write('**Pregunta para el cliente:** '+QUESTIONS[i][0]); st.write('**Argumento de venta:** '+QUESTIONS[i][1]); st.caption('Sugerencia basada en un escenario ficticio, no en una necesidad comprobada.')
    if st.button('Guardar empresa'):
        if d['dominio'] in st.session_state.crm:
            st.info('Esta empresa ya está en Mi espacio. Se conserva su ficha.')
        else:
            st.session_state.crm[d['dominio']]=dict(d,notas='',lista='',favorito=False,estado='Por contactar')
            st.success('Guardada en Mi espacio durante esta sesión.')
    st.download_button('Exportar ficha CSV',pd.DataFrame([d]).to_csv(index=False),'ficha_demo.csv')
def leads():
    heading('03 / OPORTUNIDADES','Explorar leads','Encuentra empresas y decide con qué producto iniciar la conversación.')
    if st.session_state.mode!='Demostración': st.info('Sin catálogo real integrado.'); return
    df=sample(); a,b=st.columns(2); sectors=a.multiselect('Sector',SECTORS); regions=b.multiselect('Comunidad',REGIONS); minimum=st.slider('Puntuación mínima',0,100,0)
    df=df[df.y_lead_score>=minimum]; df=df[df.sector.isin(sectors)] if sectors else df; df=df[df.ccaa.isin(regions)] if regions else df
    df=df.sort_values('y_lead_score',ascending=False)
    st.caption(f'{len(df)} de 76 empresas de demostración')
    labels=dict(zip(KEYS,['Compatibilidad']+PRODUCTS))
    labels.update(nombre='Empresa',dominio='Dominio',sector='Sector',ccaa='Territorio',num_empleados='Empleados',y_lead_score='Puntuación global')
    st.dataframe(df[['nombre','y_lead_score','sector','ccaa','num_empleados','dominio',*KEYS]].rename(columns=labels),hide_index=True)
    st.download_button('Exportar ranking',df.to_csv(index=False),'ranking_demo.csv')
    if len(df):
        d=df.loc[df.dominio==st.selectbox('Seleccionar empresa',df.dominio)].iloc[0].to_dict(); result(d)
def market():
    heading('04 / TERRITORIO','Mercado','Compara oportunidades por territorio y producto.')
    if st.session_state.mode!='Demostración': st.info('Sin datos territoriales reales.'); return
    df=sample(); a,b,c=st.columns(3); regions=a.multiselect('Territorios',REGIONS,default=REGIONS); sectors=b.multiselect('Sectores',SECTORS); metric=c.selectbox('Indicador',['Puntuación global','Número de empresas']+PRODUCTS)
    df=df[df.ccaa.isin(regions)]; df=df[df.sector.isin(sectors)] if sectors else df
    if df.empty: st.info('No hay empresas para estos filtros.'); return
    key=dict(zip(PRODUCTS,KEYS[1:])).get(metric,'y_lead_score'); g=(df.groupby('ccaa').size() if metric=='Número de empresas' else df.groupby('ccaa')[key].mean()).reindex(regions).rename('Valor').reset_index()
    chart(go.Figure(go.Bar(x=g.Valor,y=g.ccaa,orientation='h',marker_color='#CADD37')).update_layout(height=650,yaxis=dict(autorange='reversed'),xaxis_title=metric))
    coords=dict(zip(REGIONS,[(37.4,-5.99),(41.65,-.88),(43.36,-5.85),(39.57,2.65),(28.1,-15.4),(43.46,-3.81),(39.86,-4.03),(41.65,-4.72),(41.39,2.17),(39.47,-.38),(38.92,-6.34),(42.88,-8.54),(40.42,-3.7),(37.98,-1.13),(42.82,-1.64),(43.26,-2.93),(42.46,-2.45),(35.89,-5.32),(35.29,-2.94)])); m=g.dropna().copy(); m['lat']=m.ccaa.map(lambda x:coords[x][0]); m['lon']=m.ccaa.map(lambda x:coords[x][1]); chart(go.Figure(go.Densitymap(lat=m.lat,lon=m.lon,z=m.Valor,radius=40,colorscale='Viridis',text=m.ccaa)).update_layout(map=dict(style='carto-darkmatter',center=dict(lat=37,lon=-6),zoom=3)))
    st.dataframe(g,hide_index=True); st.caption('76 empresas ficticias distribuidas artificialmente entre 17 comunidades y 2 ciudades autónomas. Sin datos se muestra vacío, no cero. Mapa ilustrativo de puntos regionales, no tamaño real de mercado.')
def models():
    heading('05 / CONFIANZA','Cómo funciona','Entiende las puntuaciones y utilízalas para preparar mejores conversaciones.')
    st.caption('Segmento de referencia del estudio · 250–300 empleados · 4 familias de producto')
    st.subheader('¿Qué me dice una puntuación?'); st.write('Es una orientación de 0 a 100 para ordenar oportunidades. No indica la probabilidad de compra ni confirma que falte una solución. Una puntuación alta invita a preguntar; una baja no descarta al cliente.')
    for title,desc in zip(['Compatibilidad tecnológica']+PRODUCTS,['Posible encaje tecnológico; Microsoft no confirma Windows.','Protección del correo frente a amenazas.','Recuperación de información de Microsoft 365.','Formación de empleados en ciberseguridad.','Protección del dominio frente a suplantación.']):
        with st.container(border=True): st.markdown('**'+title+'**'); st.write(desc)
    st.subheader('De la puntuación a la conversación'); st.write('Compara productos, comienza por el de mayor puntuación y confirma con el cliente qué herramientas utiliza y qué necesita. Guarda las respuestas en Mi espacio.')
    st.info('Demostración: resultados ficticios generados a partir del dominio. Predictivo real: todavía no disponible; requiere modelos y datos de entrada validados.')
    with st.expander('Metodología y límites del estudio'):
        st.write('Puntuación global = media de las cuatro necesidades × compatibilidad / 100. Si falta una puntuación necesaria, el resultado agregado es desconocido.'); st.write('Universo sintético: 5.000 empresas. EDA: 4.300 de entrenamiento, 4.200 con puntuación global. Prueba final: 700 reservadas. División por perfiles DNS, 86/14 por filas.'); st.write('MX vacío significa desconocido; cero significa consulta evaluada sin MX. No hay métricas finales ni modelos PKL integrados. Fuente: documentación 0.1.2, 04 y 05, S08–S09.')
def workspace():
    heading('06 / SEGUIMIENTO','Mi espacio','Organiza tus contactos, listas y próximas acciones.'); st.caption('Mini CRM de sesión · exclusivamente escenarios demo · sin persistencia multiusuario')
    if st.session_state.mode!='Demostración': st.info('CRM real no integrado.'); return
    crm=st.session_state.crm
    if not crm: st.info('Guarda una empresa desde su ficha.'); return
    states=['Por contactar','Contactada','Cualificación','Cerrada']
    counters=st.container()
    for k,d in list(crm.items()):
        with st.expander(f"{d.get('nombre') or k} · {d['y_lead_score']}/100"):
            d['favorito']=st.checkbox('Favorito',d['favorito'],key=k+'fav'); d['notas']=st.text_area('Notas',d['notas'],key=k+'notes'); d['lista']=st.text_input('Lista',d['lista'],key=k+'list'); states=['Por contactar','Contactada','Cualificación','Cerrada']; d['estado']=st.selectbox('Estado',states,index=states.index(d['estado']),key=k+'state')
            if st.button('Eliminar',key=k+'del'): del crm[k]; st.rerun()
    for col,state in zip(counters.columns(4),states): col.metric(state,sum(d['estado']==state for d in crm.values()))
    st.dataframe(pd.DataFrame(crm.values())[['dominio','estado','favorito','lista']],hide_index=True); st.download_button('Exportar CRM',pd.DataFrame(crm.values()).to_csv(index=False),'crm_demo.csv'); st.caption('Campañas: ampliación futura.')
