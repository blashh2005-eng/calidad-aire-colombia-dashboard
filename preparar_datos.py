"""Genera calidad_aire_pm25.csv a partir del CSV original de datos.gov.co.

Aplica la misma limpieza de la Tarea 3 (EDA):
  1. elimina filas duplicadas exactas,
  2. normaliza nombres de departamento y municipio,
  3. reemplaza el valor centinela 99999 de 'Máximo' por NaN,
  4. se queda con PM2.5 a 24 horas (una fila por estación y año),
  5. agrega el promedio anual de PM10 de la misma estación y año.

Uso:  python preparar_datos.py [ruta_del_csv_original]
Si no se indica una ruta, descarga el CSV desde datos.gov.co.
"""
import sys
import unicodedata

import numpy as np
import pandas as pd

URL = "https://www.datos.gov.co/api/views/kekd-7v7h/rows.csv?accessType=DOWNLOAD"
SALIDA = "calidad_aire_pm25.csv"

# Nombres de departamento con tildes, para mostrarlos en el dashboard
NOMBRES = {
    "ANTIOQUIA": "Antioquia", "ARAUCA": "Arauca", "ATLANTICO": "Atlántico",
    "BOGOTA, D.C.": "Bogotá, D.C.", "BOLIVAR": "Bolívar", "BOYACA": "Boyacá",
    "CALDAS": "Caldas", "CASANARE": "Casanare", "CAUCA": "Cauca", "CESAR": "Cesar",
    "CHOCO": "Chocó", "CORDOBA": "Córdoba", "CUNDINAMARCA": "Cundinamarca",
    "HUILA": "Huila", "LA GUAJIRA": "La Guajira", "MAGDALENA": "Magdalena",
    "NARINO": "Nariño", "NORTE DE SANTANDER": "Norte de Santander",
    "RISARALDA": "Risaralda", "SANTANDER": "Santander", "VALLE DEL CAUCA": "Valle del Cauca",
}


def normalizar(texto):
    """Quita tildes, pasa a mayúsculas y elimina espacios sobrantes."""
    if pd.isna(texto):
        return texto
    sin_tildes = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return sin_tildes.upper().strip()


def main():
    origen = sys.argv[1] if len(sys.argv) > 1 else URL
    df_raw = pd.read_csv(origen)
    print("Filas originales:", len(df_raw))

    df = df_raw.drop_duplicates().copy()
    for col in ["Nombre del Departamento", "Nombre del Municipio"]:
        df[col] = df[col].map(normalizar)
    df.loc[df["Máximo"] == 99999, "Máximo"] = np.nan
    print("Filas sin duplicados:", len(df))

    # Subconjunto principal de la Tarea 3: PM2.5 con exposición de 24 horas
    pm25 = df[(df["Variable"] == "PM2.5") & (df["Tiempo de exposición (horas)"] == 24)].copy()

    # Promedio anual de PM10 por estación y año (misma tabla ancha de la Tarea 3)
    clave = ["Autoridad Ambiental", "Estación", "Año"]
    pm10 = (df[df["Variable"] == "PM10"].groupby(clave)["Promedio"].mean()
            .rename("pm10").reset_index())
    pm25 = pm25.merge(pm10, on=clave, how="left")

    salida = pd.DataFrame({
        "autoridad": pm25["Autoridad Ambiental"],
        "estacion": pm25["Estación"],
        "departamento": pm25["Nombre del Departamento"].map(NOMBRES).fillna(pm25["Nombre del Departamento"]),
        "municipio": pm25["Nombre del Municipio"].str.title(),
        "tipo_estacion": pm25["Tipo de Estación"],
        "anio": pm25["Año"],
        "pm25": pm25["Promedio"],
        "pm25_percentil98": pm25["Percentil 98"],
        "pm10": pm25["pm10"].round(3),
        "dias_medidos": pm25["No. de datos"],
        "cobertura_pct": pm25["Representatividad Temporal"],
        "dias_sobre_limite_diario": pm25["Días de excedencias"],
        "latitud": pm25["Latitud"],
        "longitud": pm25["Longitud"],
    }).sort_values(["anio", "departamento", "estacion"])

    salida.to_csv(SALIDA, index=False, encoding="utf-8")
    print(f"Guardado {SALIDA}: {len(salida)} filas, {salida.shape[1]} columnas")


if __name__ == "__main__":
    main()
