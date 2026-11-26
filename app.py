import streamlit as st
from modelo import diagnostico, escenarios, simular, optimizar
st.set_page_config(page_title='ANTICÍPATE',page_icon='📊',layout='wide')
st.title('ANTICÍPATE | Planificación financiera personal')
st.caption('Prototipo educativo. No constituye asesoramiento financiero.')
with st.sidebar:
    st.header('Datos mensuales en pesos')
    s=st.number_input('Sueldo neto',min_value=0,value=1500000,step=10000)
    f=st.number_input('Gastos fijos sin cuotas',min_value=0,value=1000000,step=10000)
    v=st.number_input('Gastos variables',min_value=0,value=200000,step=10000)
    d=st.number_input('Cuotas mensuales',min_value=0,value=100000,step=10000)
    a=st.number_input('Ahorros liquidos',min_value=0,value=3000000,step=10000)
r=diagnostico(s,f,v,d,a)
t1,t2,t3,t4,t5=st.tabs(['Diagnostico','Stress test','Monte Carlo','Optimización','Simular compra'])
with t1:
    c=st.columns(3)
    c[0].metric('Saldo mensual',f'$ {r["saldo"]:,.0f}')
    c[1].metric('Tasa de ahorro',f'{r["tasa_ahorro"]:.1%}' if s else 'No aplica')
    c[2].metric('Meses de cobertura',f'{r["cobertura"]:.2f}')
    st.write('Cobertura calculada sin ingresos ni cambios en gastos.')
with t2:
    tabla=escenarios(s,f,v,d)
    st.dataframe(tabla,hide_index=True); st.bar_chart(tabla.set_index('Escenario'))
with t3:
    st.write('Supuestos hipoteticos: sueldo nominal fijo, perdida de empleo permanente, sin rendimientos ni reempleo.')
    i=st.slider('Inflacion mensual supuesta (%)',0.,15.,3.)/100
    vol=st.slider('Volatilidad mensual (puntos porcentuales)',0.,10.,2.)/100
    p=st.slider('Probabilidad mensual supuesta de perder el empleo (%)',0.,20.,2.)/100
    riesgo,bandas=simular(s,f,v,d,a,inflacion=i,volatilidad=vol,prob_perdida=p)
    st.metric('Probabilidad simulada de deficit acumulado en 12 meses',f'{riesgo:.1%}')
    st.write(f'Casos con déficit: {round(riesgo*5000)} de 5.000 simulaciones')
    st.line_chart(bandas)
    st.caption('Percentiles de saldo acumulado; valores negativos representan necesidades de financiacion. No es una prediccion calibrada.')
with t4:
    meta=st.slider('Meses objetivo del fondo de emergencia',1,12,3)
    consumo=st.number_input('Consumo adicional reservado',min_value=0,value=0,step=1000)
    limite=st.slider('Maximo de inversion (%)',0,100,30)/100
    tabla=optimizar(r['saldo'],a,r['gastos'],meta,consumo,limite)
    if tabla is None: st.warning('No hay presupuesto suficiente para estas condiciones.')
    else:
        st.dataframe(tabla,hide_index=True); st.bar_chart(tabla.set_index('Destino'))
        st.caption('Regla de prioridad elegida para el prototipo: fondo de emergencia, inversion y ahorro adicional. No maximiza rentabilidad.')

with t5:
    st.subheader('¿Qué pasa si hago una compra con mis ahorros?')
    compra=st.number_input('Monto de la compra',min_value=0,max_value=a,value=min(a,1000000),step=10000)
    nuevo,_=simular(s,f,v,d,a-compra,inflacion=i,volatilidad=vol,prob_perdida=p)
    c=st.columns(3)
    c[0].metric('Riesgo antes',f'{riesgo:.1%}')
    c[1].metric('Riesgo después',f'{nuevo:.1%}',f'{(nuevo-riesgo)*100:+.1f} pp',delta_color='inverse')
    c[2].metric('Ahorros restantes',f'$ {a-compra:,.0f}')
    st.caption('Compra única pagada con ahorros, sin cambios en ingresos ni gastos mensuales. Se usan los mismos escenarios aleatorios para comparar.')
