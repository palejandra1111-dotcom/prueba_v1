import streamlit as st
from design_system import load_css
from views import home, analyze, leads, market, models, workspace, seed_crm
st.set_page_config(page_title='Hornetsecurity CyberProspect',layout='wide')
load_css()
pages=[st.Page(fn,title=title,default=i==0) for i,(fn,title) in enumerate(zip([home,analyze,leads,market,models,workspace],['Inicio','Analizar empresa','Explorar leads','Mercado','Cómo funciona','Mi espacio']))]
st.session_state.pages=pages
# Streamlit desplaza la navegación superior a la barra lateral en ventanas estrechas.
current=st.navigation(pages,position='hidden')
with st.container(horizontal=True, gap='xsmall', key='navigation'):
    for page in pages:
        st.page_link(page, width='content')
st.session_state.setdefault('crm',{})
st.session_state.setdefault('result',None)
st.session_state.setdefault('step',1)
a,b=st.columns([3,2]); a.markdown('<div class="brand">hornetsecurity <span> / CyberProspect</span></div>',unsafe_allow_html=True)
mode=b.radio('Modo de trabajo',['Demostración','Predictivo real'],horizontal=True,help='Demostración: empresas y puntuaciones ficticias. Predictivo real: análisis con modelos entrenados, todavía no disponible.')
st.session_state.mode=mode
if mode=='Demostración':
    seed_crm(); st.caption('MODO DEMOSTRACIÓN · Explora con empresas ficticias. No se consultan datos reales.')
else: st.warning('MODO PREDICTIVO · No disponible hasta integrar los modelos. No se generan resultados ficticios aquí.')
current.run()
