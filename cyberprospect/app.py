import streamlit as st
from design_system import load_css
from views import home, analyze, leads, market, models, workspace
st.set_page_config(page_title='Hornetsecurity CyberProspect',layout='wide')
load_css()
st.session_state.setdefault('crm',{})
st.session_state.setdefault('result',None)
st.session_state.setdefault('step',1)
a,b=st.columns([3,1]); a.markdown('**hornetsecurity / CyberProspect**')
mode=b.radio('Entorno',['Demostración','Predictivo real'],horizontal=True)
st.session_state.mode=mode
if mode=='Demostración': st.info('DEMOSTRACIÓN · Datos ficticios y puntuaciones ilustrativas')
else: st.warning('PREDICTIVO REAL · Integración pendiente. No se generan resultados simulados en este modo.')
pages=[st.Page(fn,title=title,default=i==0) for i,(fn,title) in enumerate(zip([home,analyze,leads,market,models,workspace],['Inicio','Analizar empresa','Explorar leads','Mercado','Modelos','Mi espacio']))]
st.navigation(pages,position='top').run()
