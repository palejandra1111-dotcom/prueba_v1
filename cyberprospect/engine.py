import hashlib, json
from pathlib import Path
PRODUCTS=['Email Security','365 Total Backup','Security Awareness','DMARC Manager']
KEYS=['y_compatibilidad','y_email_security','y_backup','y_awareness','y_dmarc']
def aggregate(scores):
    if any(scores.get(k) is None for k in KEYS): return None
    vals=[float(scores[k]) for k in KEYS]
    if not all(0<=v<=100 for v in vals): raise ValueError('Puntuación fuera de rango')
    return round(sum(vals[1:])/4*vals[0]/100,2)
def demo(domain):
    h=hashlib.sha256(domain.encode()).digest()
    scores=dict(zip(KEYS,[100]+[35+x%66 for x in h[:4]]))
    return scores | {'y_lead_score':aggregate(scores)}
def predict(data):
    # Deliberately disabled until the team supplies the validated input contract.
    raise RuntimeError('Modelos y contrato de entradas pendientes de integración.')
QUESTIONS=[('¿Qué protección de correo utilizan?','Explorar protección complementaria frente a amenazas de correo.'),('¿Existe backup independiente de Microsoft 365?','Explorar recuperación y continuidad de datos M365.'),('¿Con qué frecuencia forman a los empleados?','Explorar formación continua y adaptada.'),('¿Cómo gestionan DMARC y sus informes?','Explorar autenticación y gestión de dominios.')]
