"""Dashboard: Calidad del aire en Colombia - PM2.5 (2011-2025).

Tarea 4 - Programación para el análisis de datos (203008069), UNAD.
Extensión comunicativa del EDA de la Tarea 3. Ejecutar con:  streamlit run app.py
"""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st
from scipy import stats

# ------------------------------------------------------------------ configuración
st.set_page_config(page_title="Calidad del aire en Colombia", page_icon="🌫️", layout="wide")
sns.set_theme(style="whitegrid")

ARCHIVO = "calidad_aire_pm25.csv"
NORMA = 25      # µg/m³: límite anual vigente (Resolución 2254 de 2017)
META = 15       # µg/m³: límite anual desde 2030
NORMA_PM10 = 50  # µg/m³: límite anual de PM10
ROJO, NARANJA, AZUL = "#d62728", "#ff7f0e", "#1f77b4"
COLORES_TIPO = {"Fija": "#2980b9", "Indicativa": "#f39c12"}


# ------------------------------------------------------------------ datos
@st.cache_data
def cargar_datos():
    """Lee el dataset ya limpio (ver preparar_datos.py). Se guarda en caché."""
    return pd.read_csv(ARCHIVO)


@st.cache_data
def panel_estaciones_constantes(df):
    """Estaciones con dato en al menos 7 de los 9 años entre 2017 y 2025 (Tarea 3, gráfico 3.7)."""
    p17 = df[df["anio"] >= 2017].copy()
    p17["id"] = p17["autoridad"] + " | " + p17["estacion"]
    anios_por_estacion = p17.groupby("id")["anio"].nunique()
    constantes = anios_por_estacion[anios_por_estacion >= 7].index
    panel = p17[p17["id"].isin(constantes)]
    return p17.groupby("anio")["pm25"].median(), panel.groupby("anio")["pm25"].median(), len(constantes)


def filtrar(df, departamentos, tipo, anios, cobertura):
    """Aplica los filtros del panel lateral. Sin departamentos elegidos se usan todos."""
    f = df[df["anio"].between(anios[0], anios[1])]
    if departamentos:
        f = f[f["departamento"].isin(departamentos)]
    if tipo != "Todas":
        f = f[f["tipo_estacion"] == tipo]
    if cobertura > 0:
        f = f[f["cobertura_pct"] >= cobertura]
    return f


def comparar_tipos(datos):
    """Prueba t de Welch entre estaciones fijas e indicativas. Devuelve None si no hay datos suficientes."""
    fija = datos.loc[datos["tipo_estacion"] == "Fija", "pm25"]
    indicativa = datos.loc[datos["tipo_estacion"] == "Indicativa", "pm25"]
    if len(fija) < 2 or len(indicativa) < 2:
        return None
    t, p = stats.ttest_ind(fija, indicativa, equal_var=False)
    return {"fija": fija.mean(), "indicativa": indicativa.mean(), "n_fija": len(fija),
            "n_indicativa": len(indicativa), "t": t, "p": p}


def num(valor, decimales=1):
    """Número con coma decimal, como se escribe en Colombia."""
    if pd.isna(valor):
        return "—"
    return f"{valor:,.{decimales}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def mostrar(fig):
    """Dibuja la figura y la cierra para liberar memoria."""
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


# ------------------------------------------------------------------ gráficos
def grafico_tendencia(datos):
    """Nivel típico de PM2.5 por año y número de estaciones (Tarea 3, gráficos 1.6 y 3.7)."""
    tend = datos.groupby("anio").agg(estaciones=("pm25", "size"), mediana=("pm25", "median"))
    fig, ax1 = plt.subplots(figsize=(11, 4.5))
    ax1.plot(tend.index, tend["mediana"], marker="o", lw=2.2, color=AZUL, label="Nivel típico de PM2.5 en el año")
    ax1.axhline(NORMA, color=ROJO, ls=":", lw=1.8, label=f"Límite permitido hoy ({NORMA})")
    ax1.axhline(META, color=NARANJA, ls=":", lw=1.8, label=f"Límite desde 2030 ({META})")
    ax1.set_xlabel("Año")
    ax1.set_ylabel("PM2.5 (µg/m³)")
    ax1.set_xticks(tend.index)
    ax1.set_ylim(0, max(30, tend["mediana"].max() * 1.15))
    ax2 = ax1.twinx()
    ax2.bar(tend.index, tend["estaciones"], alpha=0.15, color="gray", label="Estaciones con medición (barras)")
    ax2.set_ylabel("Número de estaciones")
    ax2.grid(False)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=4, fontsize=8, frameon=False)
    ax1.set_title("¿Cómo ha cambiado la contaminación con los años?")
    return fig


def grafico_departamentos(datos):
    """Distribución de PM2.5 por departamento, 8 con más mediciones (Tarea 3, gráfico 3.2)."""
    top = datos["departamento"].value_counts().head(8).index
    sub = datos[datos["departamento"].isin(top)]
    orden = sub.groupby("departamento")["pm25"].median().sort_values(ascending=False).index
    fig, ax = plt.subplots(figsize=(11, 4.5))
    sns.boxplot(data=sub, x="departamento", y="pm25", order=orden, hue="departamento", hue_order=orden, palette="Blues_r",
                legend=False, flierprops={"marker": "o", "markerfacecolor": ROJO, "markersize": 5}, ax=ax)
    ax.axhline(NORMA, color=ROJO, ls="--", lw=1.5, label=f"Límite permitido hoy ({NORMA})")
    ax.axhline(META, color=NARANJA, ls="--", lw=1.5, label=f"Límite desde 2030 ({META})")
    ax.set_title("¿En qué departamentos hay más contaminación?")
    ax.set_xlabel("Departamento (ordenados de mayor a menor)")
    ax.set_ylabel("PM2.5 (µg/m³)")
    ax.tick_params(axis="x", rotation=25)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=8)
    return fig


def grafico_pm10_pm25(datos):
    """Relación entre PM10 y PM2.5 por estación y año (Tarea 3, gráfico 3.4)."""
    par = datos.dropna(subset=["pm10"])
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.regplot(data=par, x="pm10", y="pm25", ax=ax, scatter_kws={"alpha": 0.35, "s": 22, "color": "#2c7fb8"},
                line_kws={"color": ROJO, "label": "Tendencia general"})
    ax.axhline(NORMA, color=NARANJA, ls=":", lw=1.3, label=f"Límite de partículas finas ({NORMA})")
    ax.axvline(NORMA_PM10, color="#7f7f7f", ls=":", lw=1.3, label=f"Límite de partículas gruesas ({NORMA_PM10})")
    ax.set_title("Donde hay más partículas gruesas, suele haber más finas")
    ax.set_xlabel("Partículas gruesas, PM10 (µg/m³)")
    ax.set_ylabel("Partículas finas, PM2.5 (µg/m³)")
    ax.legend(loc="upper left", fontsize=8)
    return fig


def grafico_tipo_estacion(datos):
    """PM2.5 por departamento y tipo de estación, 6 con más mediciones (Tarea 3, gráfico 3.8)."""
    top = datos["departamento"].value_counts().head(6).index
    sub = datos[datos["departamento"].isin(top)]
    orden = sub.groupby("departamento")["pm25"].mean().sort_values(ascending=False).index
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.barplot(data=sub, x="departamento", y="pm25", hue="tipo_estacion", order=orden,
                palette=COLORES_TIPO, errorbar=("ci", 95), capsize=0.1, ax=ax)
    ax.axhline(META, color=NARANJA, ls=":", lw=1.5, label=f"Límite desde 2030 ({META})")
    ax.set_title("PM2.5 promedio según departamento y tipo de estación")
    ax.set_xlabel("Departamento")
    ax.set_ylabel("PM2.5 promedio (µg/m³)")
    ax.tick_params(axis="x", rotation=20)
    ax.legend(title="Tipo de estación", fontsize=8)
    return fig


def grafico_mismas_estaciones(df):
    """Hallazgo 2: toda la red frente a las mismas estaciones (Tarea 3, gráfico 3.7)."""
    todas, panel, n = panel_estaciones_constantes(df)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(todas.index, todas.values, marker="o", lw=2, color="#95a5a6", label="Todas las estaciones")
    ax.plot(panel.index, panel.values, marker="o", lw=2.5, color=AZUL, label=f"Las mismas {n} estaciones")
    ax.axhline(META, color=NARANJA, ls=":", lw=1.6, label=f"Límite desde 2030 ({META})")
    ax.set_title("El aire mejora, pero menos de lo que parece")
    ax.set_xlabel("Año")
    ax.set_ylabel("Nivel típico de PM2.5 (µg/m³)")
    ax.set_ylim(0, 22)
    ax.legend(fontsize=8, loc="lower left")
    return fig


def grafico_cumplimiento(df):
    """Hallazgo 1: reparto de los promedios anuales frente a los límites (Tarea 3, sección 2.1)."""
    etiquetas = ["Aire muy limpio (hasta 5)", "Cumple la meta de 2030 (5 a 15)",
                 "Cumple hoy, pero no en 2030 (15 a 25)", "Supera el límite de hoy (más de 25)"]
    categoria = pd.cut(df["pm25"], [0, 5, META, NORMA, np.inf], labels=etiquetas)
    pct = categoria.value_counts(normalize=True).sort_index() * 100
    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.barh(pct.index.astype(str), pct.values, color=["#27ae60", "#f1c40f", "#e67e22", "#c0392b"])
    for i, v in enumerate(pct.values):
        ax.text(v + 1, i, f"{v:.0f} de cada 100", va="center", fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, 70)
    ax.set_title("¿Cuántos promedios anuales cumplen los límites?")
    ax.set_xlabel("Porcentaje de los promedios anuales (2011-2025)")
    ax.set_ylabel("")
    return fig


# ------------------------------------------------------------------ secciones
def seccion_hallazgos(df):
    st.header("Hallazgos")
    st.caption("Esta sección usa todos los datos (no cambia con los filtros).")
    st.markdown(f"""
### ¿Qué analicé?
Revisé las mediciones oficiales de calidad del aire que publica el IDEAM: 398 estaciones de 21 departamentos,
entre 2011 y 2025. Me concentré en el **PM2.5**, partículas tan pequeñas que llegan al fondo de los pulmones.
Cada dato es el promedio de un año en una estación (1.292 promedios en total). La norma colombiana permite hasta
**{NORMA} microgramos por metro cúbico (µg/m³)** como promedio del año, y desde **2030** el límite bajará a **{META}**.

### ¿Qué encontré?
1. **Hoy casi todos cumplen, pero la mitad no cumpliría en 2030.** Solo 9 de cada 100 promedios anuales superan
   el límite actual, pero 50 de cada 100 superan el límite que regirá desde 2030.
2. **El aire ha mejorado, aunque menos de lo que parece.** El nivel típico del país bajó de 16,5 a 11,6 µg/m³ entre
   2017 y 2025. Pero en las 48 estaciones que midieron casi todos esos años, la baja fue de 16,8 a 13,4. Parte de la
   "mejora" aparece porque se instalaron estaciones nuevas en lugares más limpios.
3. **Los puntos más contaminados son pocos y se repiten:** zonas de tráfico pesado del Valle de Aburrá
   (estaciones Tráfico Centro y Tráfico Sur) y el suroccidente de Bogotá (Carvajal - Sevillana).
4. **Cumplir el promedio del año no evita los días malos.** Entre las estaciones que cumplen la norma de hoy pero
   no la de 2030, 4 de cada 10 tuvieron días por encima del límite diario (37 µg/m³).
5. **Las partículas gruesas y las finas suelen aparecer juntas.** Las estaciones que registran más partículas
   gruesas (PM10) casi siempre registran también más partículas finas (PM2.5). Esto no quiere decir que unas
   produzcan a las otras: las finas hacen parte de las gruesas y ambas salen de las mismas fuentes (tráfico,
   industria, quemas). Como la relación no es exacta, medir solo PM10 da una pista, pero no reemplaza medir PM2.5.
""")
    col_a, col_b = st.columns(2)
    with col_a:
        mostrar(grafico_cumplimiento(df))
    with col_b:
        mostrar(grafico_mismas_estaciones(df))
    st.markdown("""
### ¿Qué significa?
- La norma de hoy da una imagen tranquila, pero la de 2030 es mucho más exigente: la mitad de las mediciones tendría que bajar.
- Al ritmo visto en las mismas estaciones (unos 3 µg/m³ menos en 8 años), varias ciudades no llegarían a la meta.
- El problema no está repartido por todo el país: se concentra en corredores urbanos con mucho tráfico e industria.
- Un buen promedio anual puede esconder días en los que el aire es dañino, sobre todo para niños, adultos mayores
  y personas con enfermedades respiratorias.

### ¿Qué se recomendaría?
1. **Concentrar el control de emisiones** (transporte de carga, buses, industria) en los corredores críticos del
   Valle de Aburrá y el suroccidente de Bogotá.
2. **Planear desde ya la meta de 2030**, con objetivos anuales por ciudad.
3. **Medir el avance con las mismas estaciones** año tras año, para no confundir una mejora real con cambios en la red.
4. **Vigilar los días críticos**, no solo el promedio anual, y avisar a la población cuando ocurran.
5. **Mejorar la cobertura de las mediciones:** casi la mitad de los promedios se calculó con menos de tres cuartas
   partes del año, y regiones como la Orinoquía, la Amazonía y el Pacífico casi no tienen estaciones.
""")


def seccion_exploracion(datos):
    st.header("Exploración de datos")
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Registros", f"{len(datos):,}".replace(",", "."),
              help="Cada registro es el promedio de PM2.5 de una estación en un año.")
    c2.metric("Estaciones", datos[["autoridad", "estacion"]].drop_duplicates().shape[0])
    c3.metric("Promedio de PM2.5", f"{num(datos['pm25'].mean())} µg/m³",
              help="Media de los promedios anuales con los filtros activos.")
    c4.metric("Desviación estándar", f"{num(datos['pm25'].std())} µg/m³",
              help="Qué tanto se alejan las estaciones del promedio: entre más alta, más diferencias entre estaciones.")
    c5.metric(f"Superan el límite ({NORMA})", f"{num((datos['pm25'] > NORMA).mean() * 100)} %",
              help="Porcentaje de promedios anuales por encima del límite permitido hoy.")

    tabla = datos.rename(columns={
        "departamento": "Departamento", "municipio": "Municipio", "estacion": "Estación",
        "autoridad": "Autoridad ambiental", "tipo_estacion": "Tipo de estación", "anio": "Año",
        "pm25": "PM2.5 (µg/m³)", "pm25_percentil98": "PM2.5 en días altos (µg/m³)", "pm10": "PM10 (µg/m³)",
        "dias_medidos": "Días medidos", "cobertura_pct": "Parte del año medida (%)",
        "dias_sobre_limite_diario": "Días sobre el límite diario"})
    columnas = ["Año", "Departamento", "Municipio", "Estación", "Tipo de estación", "PM2.5 (µg/m³)",
                "PM10 (µg/m³)", "PM2.5 en días altos (µg/m³)", "Días medidos", "Parte del año medida (%)",
                "Días sobre el límite diario", "Autoridad ambiental"]
    st.dataframe(tabla[columnas].sort_values("PM2.5 (µg/m³)", ascending=False), hide_index=True,
                 column_config={"Año": st.column_config.NumberColumn(format="%d"),
                                "PM2.5 (µg/m³)": st.column_config.NumberColumn(format="%.1f"),
                                "PM10 (µg/m³)": st.column_config.NumberColumn(format="%.1f"),
                                "PM2.5 en días altos (µg/m³)": st.column_config.NumberColumn(format="%.1f")})
    st.caption("Tabla ordenada de mayor a menor PM2.5. Haga clic en el título de una columna para reordenarla.")
    st.download_button("Descargar estos datos (CSV)", tabla[columnas].to_csv(index=False).encode("utf-8-sig"),
                       file_name="pm25_filtrado.csv", mime="text/csv")


def seccion_visualizaciones(datos):
    st.header("Visualizaciones")
    st.caption("Los cuatro gráficos provienen del análisis de la Tarea 3 y se actualizan con los filtros.")
    mostrar(grafico_tendencia(datos))
    st.caption("Las barras grises muestran cuántas estaciones midieron cada año: al inicio eran muy pocas.")
    mostrar(grafico_departamentos(datos))
    st.caption("Cada caja reúne la mitad central de las estaciones; la raya del medio es el valor típico "
               "y los puntos rojos son casos fuera de lo común.")
    col_a, col_b = st.columns(2)
    with col_a:
        if datos["pm10"].notna().sum() >= 3:
            mostrar(grafico_pm10_pm25(datos))
            st.caption("Cada punto es una estación en un año.")
        else:
            st.info("Con estos filtros no hay suficientes estaciones que midan PM10 y PM2.5 a la vez.")
    with col_b:
        mostrar(grafico_tipo_estacion(datos))
        st.caption("La línea negra sobre cada barra indica el margen de duda del promedio: "
                   "es más larga cuando hay pocas mediciones.")


def seccion_validacion(df, datos):
    st.header("Validación estadística")
    st.subheader("¿Las estaciones fijas registran más contaminación que las indicativas?")
    nacional = comparar_tipos(df)
    c1, c2, c3 = st.columns(3)
    c1.metric("Estaciones fijas (permanentes)", f"{num(nacional['fija'])} µg/m³")
    c2.metric("Estaciones indicativas (temporales)", f"{num(nacional['indicativa'])} µg/m³")
    c3.metric("Diferencia", f"{num(nacional['fija'] - nacional['indicativa'])} µg/m³")
    st.markdown(
        "En todo el país, las estaciones **fijas** registran en promedio un poco más de PM2.5 que las "
        "**indicativas**. La prueba estadística dice que esa diferencia **no es casualidad**: sería muy raro "
        "verla si los dos tipos de estación midieran lo mismo.\n\n"
        "Pero eso **no significa que el tipo de estación cambie el aire**. Al separar Antioquia del resto "
        "del país, el resultado cambia:")
    filas = []
    for zona, parte in [("Solo Antioquia", df[df["departamento"] == "Antioquia"]),
                        ("Resto del país", df[df["departamento"] != "Antioquia"])]:
        r = comparar_tipos(parte)
        filas.append({"Zona": zona, "Fijas (µg/m³)": num(r["fija"]), "Indicativas (µg/m³)": num(r["indicativa"]),
                      "¿La diferencia es confiable?": "Sí" if r["p"] < 0.05 else "No"})
    st.dataframe(pd.DataFrame(filas), hide_index=True)
    st.markdown(
        "La diferencia nacional viene casi toda de **Antioquia**: allí las estaciones fijas están en el centro "
        "del Valle de Aburrá, con mucho tráfico, y las indicativas en municipios más pequeños. En el resto del "
        "país no hay una diferencia confiable. **Lo que importa es dónde está la estación, no de qué tipo es.**")
    with st.expander("Detalle técnico de la prueba"):
        st.write(f"Prueba t de Welch para dos grupos independientes (Tarea 3, sección 1.5): "
                 f"t = {num(nacional['t'], 2)}; valor p = {num(nacional['p'], 4)}; "
                 f"{nacional['n_fija']} promedios de estaciones fijas y {nacional['n_indicativa']} de indicativas. "
                 f"Un valor p menor que 0,05 indica que la diferencia difícilmente se debe al azar.")

    st.subheader("La misma comparación con los filtros activos")
    actual = comparar_tipos(datos)
    if actual is None:
        st.info("Con estos filtros no hay suficientes estaciones de los dos tipos para compararlas. "
                "Elija «Todas» en tipo de estación o agregue más departamentos.")
    else:
        st.write(f"Fijas: {num(actual['fija'])} µg/m³ ({actual['n_fija']} promedios) · "
                 f"Indicativas: {num(actual['indicativa'])} µg/m³ ({actual['n_indicativa']} promedios)")
        if actual["p"] < 0.05:
            st.success("Con estos filtros la diferencia es confiable: no parece casualidad.")
        else:
            st.info("Con estos filtros no hay una diferencia confiable entre los dos tipos de estación.")


# ------------------------------------------------------------------ aplicación
def main():
    st.title("Calidad del aire en Colombia: partículas finas (PM2.5), 2011-2025")
    st.caption("Promedios anuales de las estaciones de monitoreo del país. "
               "Fuente: IDEAM, Calidad del Aire en Colombia (Promedio Anual), datos.gov.co.")
    try:
        df = cargar_datos()
    except FileNotFoundError:
        st.error(f"No se encontró el archivo {ARCHIVO}. Debe estar en la misma carpeta que app.py.")
        st.stop()

    anio_min, anio_max = int(df["anio"].min()), int(df["anio"].max())
    with st.sidebar:
        st.header("Filtros")
        departamentos = st.multiselect("Departamento", sorted(df["departamento"].unique()),
                                       placeholder="Todos los departamentos",
                                       help="Deje el campo vacío para ver todo el país.")
        tipo = st.selectbox("Tipo de estación", ["Todas", "Fija", "Indicativa"],
                            help="Fija: mide de forma permanente. Indicativa: campaña temporal.")
        anios = st.slider("Años", anio_min, anio_max, (anio_min, anio_max))
        cobertura = st.slider("Parte del año con mediciones (mínimo, %)", 0, 100, 0, step=5,
                              help="Suba este valor para dejar solo los promedios calculados con buena parte "
                                   "del año. Un promedio hecho con pocos días es menos confiable.")
        datos = filtrar(df, departamentos, tipo, anios, cobertura)
        st.divider()
        st.caption(f"Mostrando {len(datos):,} de {len(df):,} promedios anuales.".replace(",", "."))
        st.caption("Los filtros aplican a Exploración, Visualizaciones y a la comparación final de Validación.")

    tab_h, tab_e, tab_v, tab_p = st.tabs(["Hallazgos", "Exploración de datos", "Visualizaciones",
                                          "Validación estadística"])
    sin_datos = "No hay mediciones con esta combinación de filtros. Amplíe los años o quite algún filtro."
    with tab_h:
        seccion_hallazgos(df)
    with tab_e:
        if len(datos):
            seccion_exploracion(datos)
        else:
            st.warning(sin_datos)
    with tab_v:
        if len(datos):
            seccion_visualizaciones(datos)
        else:
            st.warning(sin_datos)
    with tab_p:
        seccion_validacion(df, datos)


main()
