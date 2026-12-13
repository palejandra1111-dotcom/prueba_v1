import os, json, io
import pandas as pd
import streamlit as st
import joblib
from engine import FIELDS, DNS, RATES, NUM, BOOL, normalize, infer, demo
st.set_page_config(page_title='Hornetsecurity | Lead Intelligence',layout='wide')
st.markdown('''<style>.stApp {background:#f5f5f5;color:#202020} [data-testid="stMetric"] {background:white;border-left:5px solid #ef7900;padding:16px;border-radius:8px} h1,h2,h3 {color:#202020} .hero {background:#202020;color:white;padding:25px;border-radius:10px;border-bottom:5px solid #ef7900} .hero b {color:#ff941f}</style><div class="hero"><b>HORNETSECURITY</b> / LEAD INTELLIGENCE<br><h1 style="color:white;margin:8px 0">Prioriza tus oportunidades</h1>Data Science · Prototipo comercial</div>''',unsafe_allow_html=True)
LABELS=dict(zip(FIELDS,['Correo Microsoft (MX)','Microsoft autorizado (SPF)','Señal Autodiscover Microsoft','Número de registros de correo (MX)','¿Tiene SPF?','Política SPF','¿Tiene DMARC?','Política DMARC','Sector de actividad','Comunidad autónoma','Número de empleados','Uso de cloud en el sector','Incidentes en el sector','Backup en el sector','Incidentes en la región','Inversión en ciberseguridad del sector','Formación en el sector']))
@st.cache_resource
def load(path): return joblib.load(path)
path=os.getenv('HORNET_PKL'); bundle=None
if path:
    try: bundle=load(path)
    except Exception as e: st.error(f'No se pudo cargar el modelo configurado: {e}'); st.stop()
st.sidebar.header('Motor de análisis')
st.sidebar.info('PKL conectado: '+bundle['kind'] if bundle else 'DEMO VISUAL · valores ficticios fijos, sin ML')
st.caption('Oportunidad estimada según escenario sintético; no es una probabilidad de compra.')
manual,docs,guide=st.tabs(['Introducción manual','Subir documentos','Guía de datos'])
with manual:
    st.subheader('Datos de la empresa')
    name=st.text_input('Nombre o dominio (identificación, no predictor)')
    row={}
    with st.form('manual'):
        a,b=st.columns(2)
        for i,k in enumerate(FIELDS):
            with (a if i%2==0 else b):
                if k in BOOL: row[k]=st.selectbox(LABELS[k],[None,'True','False','desconocido'],format_func=lambda x:{None:'Sin dato','True':'Sí','False':'No','desconocido':'Consulta desconocida'}[x],key=k)
                elif k=='spf_policy': row[k]=st.selectbox(LABELS[k],[None,'-all','~all','?all','otro','ausente','desconocido'],key=k)
                elif k=='dmarc_policy': row[k]=st.selectbox(LABELS[k],[None,'none','quarantine','reject','ausente','desconocido'],key=k)
                elif k in RATES:
                    v=st.number_input(LABELS[k]+' (%)',min_value=0.,max_value=100.,value=None,key=k); row[k]=None if v is None else v/100
                elif k in NUM: row[k]=st.number_input(LABELS[k],min_value=0,value=None,step=1,key=k)
                else: row[k]=st.text_input(LABELS[k],key=k)
        submitted=st.form_submit_button('Generar análisis',type='primary')
    if submitted: st.session_state['records']=[{'empresa':name,**row}]
with docs:
    st.subheader('Importar información empresarial')
    st.write('CSV, Excel o JSON estructurado: una fila por empresa. PDF y Word: extracción de texto para revisión manual, sin inferir datos automáticamente.')
    st.download_button('Descargar plantilla CSV',pd.DataFrame(columns=['empresa']+FIELDS).to_csv(index=False),'plantilla.csv')
    f=st.file_uploader('Documento de empresa',type=['csv','xlsx','json','pdf','docx'])
    if f:
        try:
            if f.size>10*1024*1024: raise ValueError('Máximo 10 MB')
            ext=f.name.rsplit('.',1)[-1].lower()
            if ext in ('pdf','docx'):
                if ext=='pdf':
                    from pypdf import PdfReader
                    text='\n'.join(p.extract_text() or '' for p in PdfReader(f).pages[:50])
                else:
                    from docx import Document
                    text='\n'.join(p.text for p in Document(f).paragraphs)
                st.text_area('Texto extraído (revisar y trasladar al formulario manual)',text[:50000],height=250)
                st.warning('No se generan predicciones directamente desde texto libre. No hay OCR ni extracción automática de campos.')
            else:
                df=pd.read_csv(f) if ext=='csv' else pd.read_excel(f) if ext=='xlsx' else pd.read_json(f)
                if len(df)>500: raise ValueError('Máximo 500 empresas por lote')
                if not set(df.columns)&set(FIELDS): raise ValueError('No hay campos reconocidos; utiliza la plantilla')
                cols=['empresa']+FIELDS; edit=st.data_editor(df.reindex(columns=cols),key='preview_'+f.name)
                st.caption('Tasas en proporción 0–1. Revisa los campos antes de confirmar.')
                if st.button('Analizar empresas del documento',type='primary'): st.session_state['records']=edit.to_dict('records')
        except Exception as e: st.error(str(e))
with guide:
    st.dataframe(pd.DataFrame({'Campo técnico':FIELDS,'Nombre visible':[LABELS[k] for k in FIELDS],'Origen':['DNS' if k in DNS else 'Estadística' if k in RATES else 'Empresa' for k in FIELDS]}),hide_index=True)
    st.info('Vacío = desconocido. MX = 0 solo si se confirmó ausencia. Las tasas son estadísticas de grupos. El dominio no consulta DNS automáticamente.')
if 'records' in st.session_state:
    st.divider(); st.subheader('Resultados del análisis'); results=[]
    for i,r in enumerate(st.session_state['records']):
        try:
            n=normalize(r); required=bundle['columns'] if bundle else FIELDS
            known=sum(not pd.isna(n[k]) and n[k] not in ('__DESCONOCIDO__','desconocido') for k in required)
            if not known: raise ValueError('Introduce al menos un campo conocido')
            result=infer(bundle,r) if bundle else demo(r)
            results.append({'empresa':r.get('empresa') or f'Empresa {i+1}','cobertura':known/len(required),**{k:v for k,v in result.items() if k!='componentes'},**(result.get('componentes') or {})})
        except Exception as e: st.warning(f'Fila {i+1}: {e}')
    if results:
        out=pd.DataFrame(results); key='lead_score' if 'lead_score' in out else 'probabilidad_prioritaria'; out=out.sort_values(key,ascending=False)
        st.warning('Resultados ilustrativos fijos, NO predicciones.' if not bundle else 'Estimaciones sintéticas. La cobertura indica datos presentes, no confianza estadística.')
        a,b,c=st.columns(3); a.metric('Empresas analizadas',len(out)); b.metric('Mejor score' if key=='lead_score' else 'Mayor probabilidad de clase',f'{out[key].max():.1f}/100' if key=='lead_score' else f'{out[key].max():.1%}'); c.metric('Cobertura media',f'{out.cobertura.mean():.0%}')
        st.dataframe(out,hide_index=True); st.bar_chart(out.set_index('empresa')[key],color='#ef7900')
        st.download_button('Exportar resultados',out.to_csv(index=False),'resultados_demo.csv')
