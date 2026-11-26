import numpy as np
import pandas as pd
from scipy.optimize import linprog

def diagnostico(sueldo, fijos, variables, cuotas, ahorros):
    gastos = fijos + variables + cuotas
    saldo = sueldo - gastos
    return dict(gastos=gastos, saldo=saldo, tasa_ahorro=saldo/sueldo if sueldo else np.nan, cobertura=ahorros/gastos if gastos else np.inf)

def escenarios(sueldo, fijos, variables, cuotas):
    datos = [('Base',0,0),('Gastos +10%',.10,0),('Gastos +20%',.20,0),('Sueldo -20%',0,.20),('Sin empleo',0,1)]
    return pd.DataFrame([(n,sueldo*(1-r)-(fijos+variables)*(1+i)-cuotas) for n,i,r in datos],columns=['Escenario','Saldo'])

def simular(sueldo,fijos,variables,cuotas,ahorros,meses=12,n=5000,inflacion=.03,volatilidad=.02,prob_perdida=.02,semilla=42):
    rng=np.random.default_rng(semilla)
    saldos=np.empty((n,meses+1)); saldos[:,0]=ahorros
    gasto=np.full(n,float(fijos+variables)); empleado=np.ones(n,dtype=bool)
    for t in range(1,meses+1):
        empleado &= rng.random(n)>=prob_perdida
        if t>1: gasto *= 1+np.maximum(rng.normal(inflacion,volatilidad,n),-.99)
        saldos[:,t]=saldos[:,t-1]+sueldo*empleado-gasto-cuotas
    agotado=(saldos[:,1:]<0).any(axis=1)
    bandas=pd.DataFrame(np.percentile(saldos,[10,50,90],axis=0).T,columns=['P10','Mediana','P90'])
    return agotado.mean(),bandas

def optimizar(saldo,ahorros,gastos,meta_meses=3,gasto_min=0,inversion_max=.3):
    if saldo<0 or gasto_min>saldo: return None
    faltante=max(0,meta_meses*gastos-ahorros)
    # Maximizar primero el fondo de emergencia y luego la inversion.
    # El ahorro adicional es el destino residual.
    res=linprog([-10,-3,-1,0],A_eq=[[1,1,1,1]],b_eq=[saldo],bounds=[(0,faltante),(0,saldo*inversion_max),(0,None),(gasto_min,gasto_min)],method='highs')
    if not res.success: return None
    return pd.DataFrame({'Destino':['Fondo de emergencia','Inversion','Ahorro adicional','Consumo'], 'Monto':res.x})
