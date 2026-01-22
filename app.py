import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import plotly.express as px

# Configuración de la página
st.set_page_config(
    page_title="Precios de Casas - Mexicali",
    page_icon="🏠",
    layout="wide"
)
#estilo del sidebar
#El * significa “todo lo que esté adentro”.
st.markdown("""
<style>

/* ===== TÍTULO PRINCIPAL ===== */
h1 {
    font-size: 3rem;        /* tamaño grande */
    font-weight: 800;       /* fuerte */
    letter-spacing: -1px;   /* más elegante */
    margin-bottom: 0.3rem;
}
/* ===== Subtítulo ===== */
div[data-testid="stMarkdown"] h5 {
    font-size: 1.50rem !important;
    font-weight: 400;
    margin-top: 0rem !important;
}

/* ===== Header del Sidebar ===== */
section[data-testid="stSidebar"] h2 {
    font-size: 2rem !important;
    font-weight: 800;
    margin-bottom: 0.6rem !important;
    color: #FFFFFF;
}

/* ===== Sidebar ===== */ section[data-testid="stSidebar"] { background-color: #0F172A; }
            
/* Texto blanco */
section[data-testid="stSidebar"] * {
    color: white !important;
}
/* ===== Métricas ===== */
div[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 1.2rem;
    border-radius: 16px;
    box-shadow: 0 10px 6px rgba(62,39,35,0.1);
    border-left: 6px solid #1E3A5F
;
}

/* Handle(la bolita de la barra roja) */
div[data-baseweb="slider"] > div > div > div {
    background-color: #E0F2FE !important;
    border-radius: 50%;
}

/* ===== Tabs(los que NO ESTAN SELECCIONADOS)(los cuadrados de mapa de calor,analisis,datos )===== */
button[data-baseweb="tab"] {
    background-color: #E0F2FE;
    color: #white;
    border-radius: 10px;
    /* 🔹 Tamaño de los cuadrados */
    padding: 0.70rem 1rem;
    font-size: 1rem;
    min-height: 48px;
          
    margin-right: 4px;
}
button[data-baseweb="tab"]:hover {background-color: #1E3A5F;}/* el que esta seleccionado */
button[data-baseweb="tab"][aria-selected="true"] {/* para que se sobreen al pasar por arriva el mouse */
    background-color: #1E3A5F;
    color: white;
}

/* ===== Botón descarga ===== */
button[kind="secondary"] {
    background-color: #0F172A;
    color: white;
    border-radius: 10px;
}

/* Arreglar texto dentro del selectbox */
section[data-testid="stSidebar"] div[data-baseweb="select"] * {
    color: black !important;
}



</style>
""", unsafe_allow_html=True)

# Título principal
st.title("🗺️Mercado Inmobiliario de Mexicali")
st.markdown("##### Análisis interactivo del mercado de vivienda")
st.markdown("---")

# Cargar datos
@st.cache_data#Decorador que guarda en caché los datos para no recargarlos cada vez que el usuario interactúa
def load_data():
    # ruta de tu archivo CSV
    df = pd.read_csv('casas_mexicali.csv')
    
    # Limpiar datos
    df = df.dropna(subset=['lat', 'lon', 'precio(mxn_peso)'])#Elimina filas que tengan valores nulos (NaN) en las columnas especificadas
    df['precio_millones'] = df['precio(mxn_peso)'] / 1_000_000 #Crea una nueva columna convirtiendo el precio a millones de pesos.
    df['precio_por_m2'] = df['precio(mxn_peso)'] / df['area(m2)']
    
    return df

# Cargar datos
try:
    df = load_data()
    
    # Sidebar - Filtros
    st.sidebar.header("🔍 Filtros")
    
    # Filtro de precio
    precio_min, precio_max = st.sidebar.slider(
        "Rango de Precio (MXN)",
        min_value=int(df['precio(mxn_peso)'].min()),
        max_value=int(df['precio(mxn_peso)'].max()),
        value=(int(df['precio(mxn_peso)'].min()), int(df['precio(mxn_peso)'].max())),
        step=100000,
        format="$%d"
    )
    
    opc_habitaciones=["Todas"]+sorted(df["habitaciones"].unique())#une dos listas en una
    habitaciones=st.sidebar.selectbox(
        "Numero de habitaciones",
        opc_habitaciones,
        placeholder="Elige el numero de habitaciones..."
    )

    opc_banos=["Todas"]+sorted(df["baños"].unique())
    banos=st.sidebar.selectbox(
        "Numero de baños",
        opc_banos,
        placeholder="Elige el numero de habitaciones"
    )

    # Filtro de área
    area_min, area_max = st.sidebar.slider(
        "Rango de Área (m²)",
        min_value=int(df['area(m2)'].min()),
        max_value=int(df['area(m2)'].max()),
        value=(int(df['area(m2)'].min()), int(df['area(m2)'].max()))
    )
    

    #Filtro de tipo de propiedad
    tipos = st.sidebar.multiselect(
        "Tipo de Propiedad",
        options=df['tipo'].unique(),
       default=df['tipo'].unique()
    )
    
    # Aplicar filtros
    df_filtered = df[
        (df['precio(mxn_peso)'] >= precio_min) &
        (df['precio(mxn_peso)'] <= precio_max) &
       # (df['habitaciones'] >= habitaciones[0]) &
        #(df['habitaciones'] <= habitaciones[1]) &
        #(df['baños'] >= banos[0]) &
        #(df['baños'] <= banos[1]) &
        (df['area(m2)'] >= area_min) &
        (df['area(m2)'] <= area_max) &
        (df['tipo'].isin(tipos))
    ]
    # Filtro de habitaciones solo si no es "Todas"
    if habitaciones != "Todas":
       df_filtered = df_filtered[df_filtered['habitaciones'] == habitaciones]
    if banos!="Todas":
        df_filtered=df_filtered[df_filtered['baños']==banos]

    st.subheader("📌 Indicadores Clave del Mercado")

    # Métricas principales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🏘️ Propiedades", f"{len(df_filtered):,}")
    
    with col2:
        st.metric("💰 Precio Promedio", f"${df_filtered['precio(mxn_peso)'].mean():,.0f}")
    
    with col3:
        st.metric("📏 Área Promedio", f"{df_filtered['area(m2)'].mean():.0f} m²")
    
    with col4:
        st.metric("💵 Precio/m² Promedio", f"${df_filtered['precio_por_m2'].mean():,.0f}")
    
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        localidad_barata = df_filtered.groupby('localidad')['precio_por_m2'].mean().idxmin()
        st.metric("📉Zona Más Económica",localidad_barata)

    with col2:
        localidad_cara = df_filtered.groupby('localidad')['precio_por_m2'].mean().idxmax()
        st.metric("📈Zona Más Cara",localidad_cara)
   
    df_filtered['peso_log'] = np.log(df_filtered['precio_millones'])

    # Tabs para diferentes visualizaciones
    tab1, tab2, tab3 = st.tabs(["🗺️ Mapa de Calor", "📊 Análisis", "📋 Datos"])
    
    with tab1:
        st.subheader("Mapa de Calor de valor inmobiliario")
        
        if len(df_filtered) > 0:
            # Configurar mapa de calor con PyDeck
            #aqui es donde se centra la camara 
            view_state = pdk.ViewState(
                latitude=df_filtered['lat'].mean(),
                longitude=df_filtered['lon'].mean(),
                zoom=11,
                pitch=50
            )
            
            # Capa de mapa de calor
            heatmap_layer = pdk.Layer(
                "HeatmapLayer",
                data=df_filtered,#datos que vamos a ocupar
                get_position=['lon', 'lat'],#columnas donde estan las coordenadas tienen que ser en ese orden
                get_weight='peso_log',#de donde nos vamos a basar para poner el color(este parametro es para entre ,mas valor mas fuerte el color)
                radiusPixels=35,#
                intensity=2,
                threshold=0.03,
                opacity=0.85
            )
            
            # Capa de puntos con información
            scatterplot_layer = pdk.Layer(
                "ScatterplotLayer",
                data=df_filtered,
                get_position=['lon', 'lat'],
                get_color='[200, 30, 0, 160]',#color rojo transparente los puntos
                get_radius='precio_millones * 50',
                pickable=True,
                opacity=0.3
            )
            

            tooltip = {
                "html": """
                <b>Localidad:</b> {localidad}<br>
                <b>Precio:</b> {precio(mxn_peso)}<br>
                <b>Habitaciones:</b> {habitaciones}<br>
                <b>Baños:</b> {baños}<br>
                <b>Área:</b> {area(m2)} m²<br>
                <b>Tipo:</b> {tipo}
                """,
                "style": {
                    "backgroundColor": "#16A34A",
                    "color": "white"
                }
            }
            
            # Renderizar mapa
            r = pdk.Deck(
                layers=[heatmap_layer, scatterplot_layer],#capas encima de mi mapa que acabo de crear
                initial_view_state=view_state,
                tooltip=tooltip,#las leyendas verdes
                map_style='https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json'#el diseno del mapa
            )
            
            st.pydeck_chart(r)#aqui se dibuja el mapa
            
            # Leyenda
            st.info("🔴 **Zonas rojas**: Precios más altos | 🟡 **Zonas amarillas**: Precios más bajos")
        else:
            st.warning("No hay propiedades que coincidan con los filtros seleccionados.")
    
    with tab2:
        st.subheader("📊 Análisis de Precios")
        
        if len(df_filtered) > 0:
            col1, col2 = st.columns(2)
            
            with col1:
                # Gráfico de distribución de precios
                fig1 = px.histogram(
                    df_filtered,
                    x='precio(mxn_peso)',
                    nbins=30,
                    title='Distribución de Precios',
                    labels={'precio(mxn_peso)': 'Precio (MXN)'},
                    color_discrete_sequence=['#1f77b4']
                )
                fig1.update_layout(showlegend=False)
                st.plotly_chart(fig1, use_container_width=True)
                
                # Top 10 localidades más caras
                top_localidades = df_filtered.groupby('localidad')['precio(mxn_peso)'].mean().sort_values(ascending=False).head(10)
                fig3 = px.bar(
                    x=top_localidades.values,
                    y=top_localidades.index,
                    orientation='h',
                    title='Top 10 Localidades por Precio Promedio',
                    labels={'x': 'Precio Promedio (MXN)', 'y': 'Localidad'},
                    color=top_localidades.values,
                    color_continuous_scale='Reds'
                )
                st.plotly_chart(fig3, use_container_width=True)
            
            with col2:
                # Precio por m² vs Área
                fig2 = px.scatter(
                    df_filtered,
                    x='area(m2)',
                    y='precio_por_m2',
                    color='habitaciones',
                    size='precio(mxn_peso)',
                    title='Precio por m² vs Área',
                    labels={
                        'area(m2)': 'Área (m²)',
                        'precio_por_m2': 'Precio por m² (MXN)',
                        'habitaciones': 'Habitaciones'
                    },
                    hover_data=['localidad', 'precio(mxn_peso)']
                )
                st.plotly_chart(fig2, use_container_width=True)
                
                # Distribución por tipo de propiedad
                tipo_counts = df_filtered['tipo'].value_counts()
                fig4 = px.pie(
                    values=tipo_counts.values,
                    names=tipo_counts.index,
                    title='Distribución por Tipo de Propiedad',
                    color_discrete_sequence=px.colors.sequential.RdBu
                )
                st.plotly_chart(fig4, use_container_width=True)
            
            # Estadísticas por localidad
            st.subheader("📍 Estadísticas por Localidad")
            stats_localidad = df_filtered.groupby('localidad').agg({
                'precio(mxn_peso)': ['mean', 'min', 'max', 'count'],
                'area(m2)': 'mean',
                'precio_por_m2': 'mean'
            }).round(0)
            stats_localidad.columns = ['Precio Promedio', 'Precio Mínimo', 'Precio Máximo', 'Cantidad', 'Área Promedio', 'Precio/m² Promedio']
            stats_localidad = stats_localidad.sort_values('Precio Promedio', ascending=False)
            st.dataframe(stats_localidad, use_container_width=True)
        else:
            st.warning("No hay datos para mostrar con los filtros actuales.")
    
    with tab3:
        st.subheader("📋 Tabla de Datos Filtrados")
        
        if len(df_filtered) > 0:
            # Mostrar datos filtrados
            st.dataframe(
                df_filtered[['codigo_postal', 'tipo', 'localidad', 'precio(mxn_peso)', 
                           'habitaciones', 'baños', 'area(m2)', 'precio_por_m2']].sort_values('precio(mxn_peso)', ascending=False),
                use_container_width=True
            )
            
            # Botón de descarga
            csv = df_filtered.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="⬇️ Descargar datos filtrados (CSV)",
                data=csv,
                file_name='casas_filtradas.csv',
                mime='text/csv',
            )
        else:
            st.warning("No hay datos para mostrar.")

except FileNotFoundError:
    st.error("❌ No se encontró el archivo CSV. Por favor, asegúrate de que el archivo 'casas_mexicali.csv' esté en el mismo directorio que este script.")
    st.info("💡 **Instrucciones:**\n1. Guarda tu dataset como 'casas_mexicali.csv'\n2. Colócalo en la misma carpeta que este archivo .py\n3. Recarga la aplicación")
except Exception as e:
    st.error(f"❌ Error al cargar los datos: {str(e)}")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
        <p> © 2025 Yesica Proa | 📊 Datos: Mexicali, BC</p>
    </div>
    """,
    unsafe_allow_html=True
)
