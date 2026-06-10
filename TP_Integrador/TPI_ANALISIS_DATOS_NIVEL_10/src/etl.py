
import pandas as pd
import numpy as np

def cargar_datos(ruta: str) -> pd.DataFrame:
    try:
        return pd.read_csv(ruta)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"No se encontró el archivo: {ruta}") from exc
    except Exception as exc:
        raise RuntimeError(f"Error al cargar datos: {exc}") from exc

def normalizar_strings(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in df.select_dtypes(include=["object"]).columns:
        df[col] = df[col].astype("string").str.strip().str.lower().replace({"nan": pd.NA, "": pd.NA})
    return df

def limpiar_y_transformar(df: pd.DataFrame) -> pd.DataFrame:
    df = normalizar_strings(df.copy())
    df = df.drop_duplicates()

    df["fecha_registro"] = pd.to_datetime(df["fecha_registro"], errors="coerce")
    df["fecha_registro"] = df["fecha_registro"].fillna(df["fecha_registro"].median())

    numericas = ["edad","asistencia_pct","faltas","horas_estudio_sem","entregas_tarde","participacion_clase","uso_plataforma","nota_parcial_1","nota_parcial_2","nota_tp"]
    for col in numericas:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    rangos = {
        "edad": (17,60), "asistencia_pct": (0,100), "faltas": (0,35),
        "horas_estudio_sem": (0,25), "entregas_tarde": (0,15),
        "participacion_clase": (0,10), "uso_plataforma": (0,10),
        "nota_parcial_1": (0,100), "nota_parcial_2": (0,100), "nota_tp": (0,100)
    }
    for col, (minimo, maximo) in rangos.items():
        df.loc[(df[col] < minimo) | (df[col] > maximo), col] = np.nan
        df[col] = df[col].fillna(df[col].median())

    for col in ["comision","turno","genero","trabaja","internet","apoyo_familiar"]:
        df[col] = df[col].fillna("sin dato")

    df["promedio_final"] = df[["nota_parcial_1","nota_parcial_2","nota_tp"]].mean(axis=1).round(2)
    df["indice_constancia"] = (df["asistencia_pct"]*.45 + (10-df["entregas_tarde"])*4 + df["uso_plataforma"]*1.5 + df["participacion_clase"]*1.5).clip(0,100).round(2)
    df["riesgo_score"] = ((100-df["asistencia_pct"])*.35 + df["entregas_tarde"]*4 + (100-df["promedio_final"])*.45 + (10-df["uso_plataforma"])*1.2).clip(0,100).round(2)
    df["nivel_riesgo"] = pd.cut(df["riesgo_score"], [-1,35,60,100], labels=["Bajo","Medio","Alto"]).astype(str)
    df["estado_academico"] = pd.cut(df["promedio_final"], [-1,49.99,59.99,79.99,100], labels=["Libre","Riesgo","Regular","Promocionado"]).astype(str)
    df["mes"] = df["fecha_registro"].dt.to_period("M").astype(str)
    return df

def resumen_calidad(df_sucio, df_limpio):
    return {
        "filas_dataset_sucio": int(len(df_sucio)),
        "filas_dataset_limpio": int(len(df_limpio)),
        "duplicados_sucio": int(df_sucio.duplicated().sum()),
        "duplicados_limpio": int(df_limpio.duplicated().sum()),
        "nulos_sucio": int(df_sucio.isna().sum().sum()),
        "nulos_limpio": int(df_limpio.isna().sum().sum()),
    }
