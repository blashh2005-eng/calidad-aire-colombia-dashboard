# Calidad del aire en Colombia: partículas finas (PM2.5), 2011-2025

[![Abrir en Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://calidad-aire-colombia-pm25-unad-lolaya.streamlit.app)

**Dashboard publicado:** https://calidad-aire-colombia-pm25-unad-lolaya.streamlit.app

## Descripción del proyecto

Este proyecto presenta, en un dashboard interactivo hecho con Streamlit, los resultados de un análisis exploratorio de datos (EDA) sobre la contaminación del aire por partículas finas (PM2.5) en Colombia. El PM2.5 son partículas tan pequeñas que llegan al fondo de los pulmones, y por eso es el contaminante que más preocupa a las autoridades de salud y ambiente. El dashboard está pensado para personas que toman decisiones y no son especialistas en datos: explica qué se encontró, qué significa y qué se recomienda.

Se usó el conjunto de datos abierto **Calidad del Aire en Colombia (Promedio Anual)** del IDEAM, publicado en [datos.gov.co](https://www.datos.gov.co/Ambiente-y-Desarrollo-Sostenible/Calidad-Del-Aire-En-Colombia-Promedio-Anual-/kekd-7v7h). Se eligió porque es una fuente oficial, cubre 15 años (2011-2025), tiene estaciones en buena parte del país y permite comparar los resultados con un límite legal: la Resolución 2254 de 2017 fija un máximo anual de 25 µg/m³, que bajará a 15 µg/m³ desde 2030.

El dashboard no es un análisis nuevo: es la versión comunicativa del EDA de la Tarea 3 del curso. Usa los mismos datos, los mismos gráficos y la misma prueba estadística, pero con filtros interactivos y lenguaje sencillo.

## Captura de pantalla

![Dashboard funcionando](captura_dashboard.png)

![Sección de hallazgos](captura_hallazgos.png)

## Hallazgos principales del EDA

- **Hoy casi todos cumplen, pero la mitad no cumpliría en 2030.** Solo el 9 % de los promedios anuales supera el límite actual (25 µg/m³), pero el 50 % supera el límite que regirá desde 2030 (15 µg/m³).
- **El aire ha mejorado, aunque menos de lo que parece.** El nivel típico del país bajó de 16,5 a 11,6 µg/m³ entre 2017 y 2025; en las mismas 48 estaciones la baja fue de 16,8 a 13,4, porque parte del descenso se debe a estaciones nuevas en lugares más limpios.
- **Los puntos críticos son pocos y urbanos:** corredores de tráfico del Valle de Aburrá y el suroccidente de Bogotá.
- **Cumplir el promedio anual no evita días malos:** 4 de cada 10 estaciones que cumplen la norma de hoy, pero no la de 2030, tuvieron días por encima del límite diario (37 µg/m³).
- **La diferencia entre estaciones fijas e indicativas depende del lugar, no del tipo de estación.** A nivel nacional la diferencia es estadísticamente significativa (prueba t de Welch, p = 0,0097), pero viene casi toda de Antioquia; en el resto del país no es significativa.

## Qué contiene el dashboard

| Sección | Contenido |
|---|---|
| Panel lateral | Filtros por departamento, tipo de estación, rango de años y parte del año con mediciones |
| Hallazgos | Narrativa para audiencia no técnica: qué analicé, qué encontré, qué significa y qué se recomendaría |
| Exploración de datos | Métricas (registros, promedio, desviación estándar) y tabla filtrable con descarga |
| Visualizaciones | Cuatro gráficos de la Tarea 3 que se actualizan con los filtros |
| Validación estadística | Prueba t de Welch explicada en lenguaje claro |

## Archivos del repositorio

| Archivo | Descripción |
|---|---|
| `app.py` | Código del dashboard |
| `calidad_aire_pm25.csv` | Datos del dashboard: 1.292 promedios anuales de PM2.5 (una fila por estación y año) |
| `preparar_datos.py` | Limpieza de la Tarea 3: genera `calidad_aire_pm25.csv` a partir del CSV original del IDEAM |
| `requirements.txt` | Librerías necesarias |
| `captura_dashboard.png`, `captura_hallazgos.png` | Capturas de pantalla |

## Instalación y ejecución local

Se necesita Python 3.10 o superior.

1. Descargar o clonar el repositorio:
   ```bash
   git clone https://github.com/blashh2005-eng/calidad-aire-colombia-dashboard.git
   cd calidad-aire-colombia-dashboard
   ```
2. (Opcional) Crear y activar un entorno virtual:
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS o Linux
   ```
3. Instalar las librerías:
   ```bash
   pip install -r requirements.txt
   ```
4. Ejecutar el dashboard:
   ```bash
   streamlit run app.py
   ```
5. Abrir en el navegador la dirección http://localhost:8501

Para reconstruir los datos desde la fuente original (opcional):

```bash
python preparar_datos.py
```

El script descarga el CSV de datos.gov.co (unos 9 MB), elimina los 13.938 registros duplicados, unifica los nombres de departamentos y municipios y deja solo las mediciones de PM2.5 con exposición de 24 horas. Como el portal se actualiza, una descarga posterior puede traer más registros que los usados aquí (descarga del 3 de diciembre de 2026).

## Autor

- **Estudiante:** Luis Fernando Olaya
- **Curso:** Programación para el análisis de datos (203008069), grupo 203008069_51 — Tarea 4: Comunicación de resultados mediante dashboard interactivo
- **Universidad:** Universidad Nacional Abierta y a Distancia (UNAD), Escuela de Ciencias Básicas, Tecnología e Ingeniería (ECBTI)
- **Fecha:** diciembre de 2026

## Uso de inteligencia artificial

El código base y la revisión del dashboard se hicieron con apoyo de Claude (Anthropic). El uso de IA está documentado en el notebook de la Tarea 4, en los ejercicios T4-A, T4-B y T4-C.
