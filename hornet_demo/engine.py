import numpy as np
import pandas as pd
DNS=['mx_microsoft_detectado','spf_microsoft_detectado','autodiscover_microsoft','num_registros_mx','spf_configurado','spf_policy','dmarc_configurado','dmarc_policy']
RATES=['tasa_adopcion_cloud_sector','tasa_incidentes_sector','tasa_backup_sector','tasa_incidentes_region','tasa_aumento_inversion_ciber_sector','tasa_formacion_ciber_sector']
FIELDS=DNS+['sector','ccaa','num_empleados']+RATES
NUM=['num_registros_mx','num_empleados']+RATES
PARTS=['y_compatibilidad','y_email_security','y_backup','y_awareness','y_dmarc']
DM={'ausente':100,'none':75,'quarantine':25,'reject':0}
BOOL=[DNS[i] for i in [0,1,2,4,6]]
def normalize(row):
    out={}
    for k in FIELDS:
        v=row.get(k)
        if pd.isna(v) or str(v).strip()=='': v=None
        if str(row.get(k+'_faltante','0')) in ('1','1.0','True'): v=None
        if k in NUM:
            if v is None: out[k]=np.nan; continue
            n=float(v)
            if not np.isfinite(n) or n<0 or (k in RATES and n>1) or (k not in RATES and n!=int(n)): raise ValueError(f'Valor inválido: {k}')
            out[k]=n
        elif k in BOOL:
            mapping={'true':'True','false':'False','1':'True','0':'False','1.0':'True','0.0':'False','sí':'True','si':'True','no':'False','desconocido':'desconocido'}
            out[k]='__DESCONOCIDO__' if v is None else mapping[str(v).lower()]
        else: out[k]='__DESCONOCIDO__' if v is None else str(v).strip()
    return out

def infer(bundle,row):
    X=pd.DataFrame([normalize(row)])[bundle['columns']]; k=bundle['kind']; parts=None
    if k=='cls':
        p=float(bundle['model'].predict_proba(X)[0,1]); return {'probabilidad_prioritaria':p,'prioritaria':bool(p>=bundle['threshold'])}
    if k=='reg': score=float(np.clip(bundle['model'].predict(X)[0],0,100))
    elif k=='hurdle':
        a,b=bundle['models']; score=float(a.predict_proba(X)[0,1]*np.clip(b.predict(X)[0],0,100))
    elif k in ('micro','hybrid','rule'):
        if k=='rule':
            parts=dict(bundle['medians']); vals=X[DNS[:3]].iloc[0].map({'True':1,'False':0}); count=vals.sum(min_count=1)
            if pd.notna(count): parts[PARTS[0]]=70+10*count if count>0 else 0
        else: parts={p:float(np.clip(m.predict(X)[0],0,100)) for p,m in bundle['models'].items()}
        if k in ('rule','hybrid') and X.iloc[0]['dmarc_policy'] in DM: parts[PARTS[-1]]=DM[X.iloc[0]['dmarc_policy']]
        score=float(np.mean([parts[p] for p in PARTS[1:]])*parts[PARTS[0]]/100)
    else: raise ValueError('Tipo de PKL no compatible')
    return {'lead_score':score,'componentes':parts}

def demo(row):
    # Valores ficticios fijos: nunca se presentan como inferencia ML.
    return {'lead_score':69.75,'componentes':dict(zip(PARTS,[90,80,60,70,100]))}
