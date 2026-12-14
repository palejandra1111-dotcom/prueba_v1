import streamlit as st
from pathlib import Path
COLORS={'bg':'#091621','surface':'#183140','accent':'#CADD37','text':'#FFFFFF','muted':'#AABCC8','cyan':'#00BCD4'}
def load_css():
    st.markdown('<style>'+ (Path(__file__).parent/'assets/style.css').read_text()+'</style>',unsafe_allow_html=True)
def hero():
    st.markdown('''<div class="hero"><small>HORNETSECURITY / INTELIGENCIA COMERCIAL</small><h1>CyberProspect.</h1><h3>Inteligencia que impulsa tus ventas.</h3><p>Descubre, analiza y prioriza oportunidades de ciberseguridad.</p></div>''',unsafe_allow_html=True)
def chart(fig):
    fig.update_layout(template='plotly_dark',paper_bgcolor=COLORS['bg'],plot_bgcolor=COLORS['surface'],font_color=COLORS['text'],margin=dict(l=25,r=25,t=35,b=25))
    st.plotly_chart(fig,use_container_width=True)

def heading(kicker,title,subtitle):
    from html import escape
    st.markdown(f'<section class="pagehead"><small>{escape(kicker)}</small><h1>{escape(title)}</h1><p>{escape(subtitle)}</p></section>',unsafe_allow_html=True)
