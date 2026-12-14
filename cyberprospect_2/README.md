# Hornetsecurity CyberProspect v0.1.0
Prototipo UX/UI, 14/12/2026. Python 3.11+. Ejecutar desde esta carpeta:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Modo demo: 24 empresas ficticias independientes del dataset oficial; puntuaciones deterministas por hash de dominio, no ML. Modo real bloqueado hasta disponer de PKL confiables, contrato de entradas, preprocesamiento y evaluación. No hay DNS real. CSV/XLSX permiten seleccionar una fila; PDF extrae texto para transcripción manual (sin OCR). CRM en sesión, sin persistencia. Mapa requiere conexión para teselas. No subir documentos confidenciales a un despliegue público.

Arquitectura: app.py navegación; views.py pantallas; design_system.py y assets/style.css identidad; engine.py lógica independiente y adaptador pendiente. Para FS: sustituir predict por integración validada; conservar nulos, procedencia y versión, no cargar PKL no confiables. La agregación documentada está en engine.aggregate; no imputar etiquetas ausentes.

Referencias: KB 0.1.2, 00, 01 (S01), 04 y 05 (S08–S09), 06 y 07. Diseño confirmado por interlocutora en chat 14/12/2026, no aprobación colectiva. Paleta provisional; referencia estructural Nonlinear app.py/design_system.py. Pendiente EDA original y primer Streamlit ML. No se ha modificado la KB: incorporar decisiones UX a 06 y avance a 07 tras revisión; registrar publicación en 09.

## v0.2.0 — revisión UX (14/12/2026)
Inicio operativo con CRM precargado; catálogo demo de 76 empresas; 17 CCAA y Ceuta/Melilla; filtros de territorio, sector e indicador; títulos y CSS unificados; explicación comercial de scores. Sectores provisionales: falta el CSV de entrenamiento para verificar categorías exactas. No se ha ejecutado Streamlit en el entorno de preparación. El modo real sigue bloqueado. Decisiones de UX confirmadas en el chat; publicación Git y actualización de 06/07/09 pendientes de revisión del equipo. No sustituye KB 0.1.2.
