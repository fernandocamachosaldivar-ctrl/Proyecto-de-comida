import streamlit as st
import pandas as pd
import re

# 1. Configuración de la página
st.set_page_config(page_title="Recetario Maestro - Metodo Oro", layout="wide")

# 2. Función para cargar datos
@st.cache_data
def cargar_datos():
    path = "proyecto_comida.csv"
    df = pd.read_csv(path, encoding='utf-8-sig')
    
    # Alineamos columnas según tu imagen
    df.columns = ['Semana', 'Día', 'Momento', 'Platillo', 'Ingredientes', 'Preparacion']
    
    # Limpieza básica
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].str.strip()
            
    return df

df = cargar_datos()

# 3. Lógica para sumar ingredientes
def procesar_compras(platillos_seleccionados, personas):
    totales = {}
    # Buscamos en todo el dataframe sin importar la semana
    seleccion = df[df['Platillo'].isin(platillos_seleccionados)]
    
    for _, fila in seleccion.iterrows():
        lista_ing = str(fila['Ingredientes']).split(',')
        for item in lista_ing:
            item = item.strip()
            match = re.match(r"([0-9.]+)\s*(\w+.*)", item)
            if match:
                cantidad = float(match.group(1)) * personas
                nombre = match.group(2).lower().strip()
                if nombre in totales:
                    if isinstance(totales[nombre], float):
                        totales[nombre] += cantidad
                else:
                    totales[nombre] = cantidad
            else:
                nombre = item.lower()
                totales[nombre] = "Al gusto"
    return totales

# --- INTERFAZ DE USUARIO ---
st.title("🍴 Planificador de Comidas Libre")
st.write("Selecciona cualquier platillo de la base de datos sin restricciones de semanas.")

# Sidebar simplificado
with st.sidebar:
    st.header("👥 Configuración")
    num_personas = st.number_input("¿Para cuántas personas?", min_value=1, value=1)
    st.divider()
    st.write(f"Total de platillos disponibles: {len(df)}")

# --- SELECTORES GLOBALES POR MOMENTO ---
# Aquí obtenemos los platos únicos de toda la base de datos
st.subheader("📌 Arma tu menú ideal")
c_des, c_com, c_cen = st.columns(3)

with c_des:
    st.markdown("### ☕ Todos los Desayunos")
    # Filtramos por momento y quitamos duplicados de nombre
    todos_desayunos = sorted(df[df['Momento'] == 'Desayuno']['Platillo'].unique())
    sel_des = st.multiselect("Busca desayunos:", todos_desayunos)

with c_com:
    st.markdown("### 🍱 Todas las Comidas")
    todas_comidas = sorted(df[df['Momento'] == 'Comida']['Platillo'].unique())
    sel_com = st.multiselect("Busca comidas:", todas_comidas)

with c_cen:
    st.markdown("### 🌙 Todas las Cenas")
    todas_cenas = sorted(df[df['Momento'] == 'Cena']['Platillo'].unique())
    sel_cen = st.multiselect("Busca cenas:", todas_cenas)

todas_elecciones = sel_des + sel_com + sel_cen

# --- RESULTADOS ---
if todas_elecciones:
    tab_compras, tab_recetas = st.tabs(["🛒 Lista de Súper Total", "📖 Instrucciones de Preparación"])
    
    with tab_compras:
        st.subheader("Resumen de ingredientes para comprar:")
        res = procesar_compras(todas_elecciones, num_personas)
        
        items = []
        for ing, cant in res.items():
            items.append({"Ingrediente": ing.capitalize(), "Cantidad Total": cant})
        
        # Mostramos la tabla sumada
        st.dataframe(pd.DataFrame(items), use_container_width=True, hide_index=True)
        
    with tab_recetas:
        for p in todas_elecciones:
            # Buscamos la primera coincidencia del plato
            r = df[df['Platillo'] == p].iloc[0]
            with st.expander(f"📝 {p.upper()} (Semana {r['Semana']})"):
                col_i, col_p = st.columns([1, 2])
                with col_i:
                    st.write("**🛒 Ingredientes necesarios:**")
                    for ing in r['Ingredientes'].split(','):
                        st.write(f"- {ing.strip()}")
                with col_p:
                    st.write("**👨‍🍳 Procedimiento:**")
                    st.info(r['Preparacion'])
else:
    st.info("👈 Selecciona los platos que quieras comer para ver la lista de ingredientes y los pasos.")