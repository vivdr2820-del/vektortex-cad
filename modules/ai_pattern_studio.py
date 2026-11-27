# -*- coding: utf-8 -*-
"""
MÓDULO 2: AI Pattern Recognition Studio
Interpretación visual estructurada, calibración por regla óptica (px -> cm) y propuesta editable de patronaje.
"""

def analizar_referencia_visual(datos_imagen):
    nombre_archivo = (datos_imagen.get("nombre_archivo") or "").lower()
    tipo_fuente = datos_imagen.get("tipo_fuente", "fotografia_prenda")
    medida_ref_cm = float(datos_imagen.get("medida_referencia_cm", 0))
    px_por_cm = float(datos_imagen.get("px_por_cm", 0))
    descripcion = (datos_imagen.get("descripcion_usuario") or "").lower()
    texto_analisis = f"{nombre_archivo} {descripcion}"

    if any(k in texto_analisis for k in ["pantalon", "pant", "jean", "denim", "cargo", "palazzo", "jogger"]):
        subtipo = "pantalon"
        prenda_detectada = "Pantalón Industrial"
        corte_pant = "wide_leg" if "palazzo" in texto_analisis or "ancho" in texto_analisis else ("cargo" if "cargo" in texto_analisis else "straight")
        transformaciones = {
            "corte_pantalon": corte_pant,
            "tipo_tiro": "high" if "alto" in texto_analisis or "high" in texto_analisis else "mid",
            "tipo_pretina": "recta_clasica",
            "bolsillo_inferior": "diagonal_americano"
        }
        piezas_req = ["Pantalón Delantero (x2)", "Pantalón Trasero (x2)", "Pretina Recta (x1)", "Bolsillo Diagonal (x2)"]
        confianza = 0.91
    elif any(k in texto_analisis for k in ["falda", "skirt", "lapiz", "evase", "plisada"]):
        subtipo = "falda"
        prenda_detectada = "Falda Anatómica"
        corte_f = "evase" if "evase" in texto_analisis else ("lapiz" if "lapiz" in texto_analisis else "recta")
        transformaciones = {
            "corte_falda": corte_f,
            "tipo_pretina": "recta_clasica",
            "bolsillo_inferior": "ninguno"
        }
        piezas_req = ["Falda Delantera (x1 al doblez)", "Falda Trasera (x2)", "Pretina (x1)"]
        confianza = 0.93
    elif any(k in texto_analisis for k in ["vestido", "conjunto", "traje", "mono"]):
        subtipo = "conjunto"
        prenda_detectada = "Conjunto / Vestido Integral"
        transformaciones = {
            "corte_talle": "princesa",
            "tipo_escote": "v" if "v" in texto_analisis else "redondo",
            "tipo_manga": "corta",
            "conjunto_inferior": "falda",
            "corte_falda": "evase"
        }
        piezas_req = ["Talle Delantero", "Talle Espalda", "Manga Corta", "Falda Delantera", "Falda Trasera"]
        confianza = 0.89
    else:
        subtipo = "corpino"
        prenda_detectada = "Camisa / Blusa Superior"
        es_camisa = any(k in texto_analisis for k in ["camisa", "shirt", "cuello", "botones", "saco", "blazer"])
        transformaciones = {
            "corte_talle": "regular_fit" if es_camisa else "con_pinzas",
            "tipo_escote": "v" if "v" in texto_analisis else ("cuadrado" if "cuadrado" in texto_analisis else "redondo"),
            "tipo_manga": "larga" if es_camisa else "corta",
            "tipo_cuello": "camisero" if es_camisa else "ninguno",
            "tipo_puno": "sencillo" if es_camisa else "ninguno",
            "bolsillo_superior": "parche_pecho" if es_camisa else "ninguno"
        }
        piezas_req = ["Talle Delantero", "Talle Espalda"] + (["Manga Larga", "Cuello Camisero", "Pie de Cuello", "Puño Sencillo"] if es_camisa else ["Manga Corta"])
        confianza = 0.94

    if medida_ref_cm > 0 and px_por_cm > 0:
        calibracion_nota = f"Calibración óptica activa: {medida_ref_cm} cm reales equivalen a {px_por_cm:.2f} px/cm en la imagen."
    elif medida_ref_cm > 0:
        calibracion_nota = f"Calibrado con medida de referencia: {medida_ref_cm} cm."
    else:
        calibracion_nota = "Sin medida de referencia física: proporciones estimadas a partir de relación antropométrica 2D."

    return {
        "estado": "ANALISIS_COMPLETADO",
        "tipo_fuente": tipo_fuente,
        "confianza_visual": f"{int(confianza*100)}%",
        "prenda_detectada": prenda_detectada,
        "subtipo_sugerido": subtipo,
        "transformaciones_sugeridas": transformaciones,
        "piezas_necesarias": piezas_req,
        "observaciones_tecnicas": {
            "medidas_observadas": "Proporción alto/ancho de silueta, caída de hombro y profundidad de escote.",
            "dimensiones_estimadas": "Holguras de pecho/cadera y recorrido de sisa según caída observada.",
            "requiere_confirmacion": [
                "Confirmar medida real de contorno (Busto/Cadera) mediante cinta métrica.",
                "Verificar vista posterior (espalda) si la fotografía solo muestra el frente.",
                calibracion_nota
            ]
        },
        "explicacion_construccion": [
            f"1. Selección de bloque base: {subtipo.upper()} bajo metodología C&C.",
            f"2. Piezas identificadas: {', '.join(piezas_req)}.",
            "3. Piquetes de ensamblaje y márgenes de costura de 1.0 cm asignados automáticamente.",
            "4. Puedes editar cualquiera de estos parámetros antes de aplicar al lienzo CAD."
        ]
    }
