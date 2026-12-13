# Hornetsecurity · demo Full Stack
Instalar: `python -m pip install -r requirements.txt`.
Ejecutar: `streamlit run app.py` desde esta carpeta.
Modo visual por defecto: resultados ficticios fijos, no predicciones. Para conectar un PKL de fase 3 de confianza, configurar HORNET_PKL con su ruta (PowerShell: `$env:HORNET_PKL="C:\ruta\modelo.pkl"`). Usar exactamente las versiones de entrenamiento, incluyendo CatBoost/XGBoost/LightGBM si procede. No cargar PKL de usuarios: joblib puede ejecutar código.

CSV/XLSX/JSON: campos técnicos de la plantilla; tasas 0–1. Manual: tasas en porcentaje. PDF/DOCX: texto para revisión humana y traslado al formulario, sin OCR. No hay consultas DNS, enriquecimiento ni persistencia implementados. No subir información confidencial a despliegues públicos. Validar categorías contra el contrato final. El adaptador reproduce infer de fase 3, no garantiza compatibilidad con fase 2. Los valores ausentes se conservan; las categorías explícitas desconocidas se distinguen de vacíos. La cobertura no mide confianza. La demo no incluye mapa, pendiente de coordenadas verificadas.

Referencias: guía PKL 13/12/2026, notebook Final Explicado (sets, prep, infer), KB 0.1.2, 04/05, D04/D09, 07. Propuesta de interfaz sin aprobación; falta PKL ganador, prueba de paridad y validación de integración. Registrar avance en 07 y contrato aprobado en 06; no se modifican fuentes oficiales.
