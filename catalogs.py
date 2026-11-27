# -*- coding: utf-8 -*-
"""
VektorTex CAD V13 Enterprise — Catálogos Antropométricos, Tejidos y Reglas de Gradación Industrial
"""

TALLAS_CATALOGO = {
    "dama": {
        "XS": {"busto": 84, "cintura": 64, "cadera": 90, "talle_del": 41, "talle_esp": 38.5, "ancho_espalda": 34, "altura_busto": 24, "separacion_busto": 17, "largo_falda": 55, "largo_pantalon": 98, "tiro": 25, "largo_manga": 58, "contorno_brazo": 27, "puno_base": 18, "cuello": 35},
        "S":  {"busto": 88, "cintura": 68, "cadera": 94, "talle_del": 42, "talle_esp": 39.5, "ancho_espalda": 35, "altura_busto": 25, "separacion_busto": 18, "largo_falda": 58, "largo_pantalon": 100, "tiro": 26, "largo_manga": 59, "contorno_brazo": 28.5, "puno_base": 19, "cuello": 36.5},
        "M":  {"busto": 92, "cintura": 72, "cadera": 98, "talle_del": 43, "talle_esp": 40.0, "ancho_espalda": 36, "altura_busto": 26, "separacion_busto": 19, "largo_falda": 60, "largo_pantalon": 102, "tiro": 27, "largo_manga": 60, "contorno_brazo": 30, "puno_base": 20, "cuello": 38},
        "L":  {"busto": 98, "cintura": 78, "cadera": 104, "talle_del": 44, "talle_esp": 41.0, "ancho_espalda": 38, "altura_busto": 27, "separacion_busto": 20, "largo_falda": 62, "largo_pantalon": 104, "tiro": 28.5, "largo_manga": 61, "contorno_brazo": 32, "puno_base": 21, "cuello": 39.5},
        "XL": {"busto": 104, "cintura": 84, "cadera": 110, "talle_del": 45, "talle_esp": 42.0, "ancho_espalda": 40, "altura_busto": 28, "separacion_busto": 21, "largo_falda": 64, "largo_pantalon": 105, "tiro": 30, "largo_manga": 62, "contorno_brazo": 34, "puno_base": 22, "cuello": 41},
    },
    "caballero": {
        "S":  {"busto": 94, "cintura": 78, "cadera": 94, "talle_del": 45, "talle_esp": 44.5, "ancho_espalda": 42, "altura_busto": 24, "separacion_busto": 20, "largo_falda": 60, "largo_pantalon": 104, "tiro": 27, "largo_manga": 62, "contorno_brazo": 32, "puno_base": 22, "cuello": 38},
        "M":  {"busto": 100, "cintura": 84, "cadera": 100, "talle_del": 46, "talle_esp": 45.5, "ancho_espalda": 44, "altura_busto": 25, "separacion_busto": 21, "largo_falda": 60, "largo_pantalon": 106, "tiro": 28, "largo_manga": 64, "contorno_brazo": 34, "puno_base": 23, "cuello": 40},
        "L":  {"busto": 106, "cintura": 90, "cadera": 106, "talle_del": 47.5, "talle_esp": 47.0, "ancho_espalda": 46, "altura_busto": 26, "separacion_busto": 22, "largo_falda": 60, "largo_pantalon": 108, "tiro": 29.5, "largo_manga": 65.5, "contorno_brazo": 36, "puno_base": 24, "cuello": 42},
        "XL": {"busto": 112, "cintura": 98, "cadera": 112, "talle_del": 49, "talle_esp": 48.5, "ancho_espalda": 48, "altura_busto": 27, "separacion_busto": 23, "largo_falda": 60, "largo_pantalon": 110, "tiro": 31, "largo_manga": 67, "contorno_brazo": 38, "puno_base": 25, "cuello": 44},
    },
    "infantil": {
        "4A":  {"busto": 58, "cintura": 54, "cadera": 60, "talle_del": 26, "talle_esp": 25.5, "ancho_espalda": 25, "altura_busto": 15, "separacion_busto": 12, "largo_falda": 30, "largo_pantalon": 62, "tiro": 18, "largo_manga": 38, "contorno_brazo": 20, "puno_base": 15, "cuello": 28},
        "6A":  {"busto": 62, "cintura": 56, "cadera": 65, "talle_del": 29, "talle_esp": 28.5, "ancho_espalda": 27, "altura_busto": 16.5, "separacion_busto": 13, "largo_falda": 35, "largo_pantalon": 70, "tiro": 19.5, "largo_manga": 43, "contorno_brazo": 21.5, "puno_base": 15.5, "cuello": 29.5},
        "8A":  {"busto": 66, "cintura": 58, "cadera": 70, "talle_del": 32, "talle_esp": 31.5, "ancho_espalda": 29, "altura_busto": 18, "separacion_busto": 14, "largo_falda": 40, "largo_pantalon": 78, "tiro": 21, "largo_manga": 48, "contorno_brazo": 23, "puno_base": 16, "cuello": 31},
        "10A": {"busto": 72, "cintura": 61, "cadera": 76, "talle_del": 35, "talle_esp": 34.5, "ancho_espalda": 31, "altura_busto": 19.5, "separacion_busto": 15, "largo_falda": 45, "largo_pantalon": 86, "tiro": 22.5, "largo_manga": 52, "contorno_brazo": 24.5, "puno_base": 17, "cuello": 32.5},
    },
    "juvenil": {
        "12A": {"busto": 78, "cintura": 63, "cadera": 83, "talle_del": 38, "talle_esp": 36.5, "ancho_espalda": 32.5, "altura_busto": 21.5, "separacion_busto": 16, "largo_falda": 49, "largo_pantalon": 92, "tiro": 23.5, "largo_manga": 55, "contorno_brazo": 25.5, "puno_base": 17.5, "cuello": 34},
        "14A": {"busto": 82, "cintura": 65, "cadera": 88, "talle_del": 40, "talle_esp": 38.0, "ancho_espalda": 33.5, "altura_busto": 23.0, "separacion_busto": 16.8, "largo_falda": 52, "largo_pantalon": 96, "tiro": 24.5, "largo_manga": 57, "contorno_brazo": 26.5, "puno_base": 18, "cuello": 34.8},
    }
}

TEJIDOS_CATALOGO = {
    "plano_algodon":   {"nombre": "Tejido Plano (Popelina / Lino)", "stretch_h": 0,  "stretch_v": 0,  "gramaje": "130 g/m²", "gramaje_num": 130, "caida": 0.45, "color_base": "#ffffff", "precio_m2": 6.50},
    "sarga_denim":     {"nombre": "Sarga / Gabardina / Denim",      "stretch_h": 2,  "stretch_v": 0,  "gramaje": "280 g/m²", "gramaje_num": 280, "caida": 0.25, "color_base": "#f1f5f9", "precio_m2": 9.80},
    "punto_jersey":    {"nombre": "Punto Jersey / Algodón Stretch", "stretch_h": 15, "stretch_v": 5,  "gramaje": "180 g/m²", "gramaje_num": 180, "caida": 0.72, "color_base": "#fefce8", "precio_m2": 7.40},
    "lycra_deportiva": {"nombre": "Lycra / Elastano Deportivo",     "stretch_h": 30, "stretch_v": 20, "gramaje": "220 g/m²", "gramaje_num": 220, "caida": 0.85, "color_base": "#ecfdf5", "precio_m2": 11.20},
    "encaje_tul":      {"nombre": "Encaje / Tul / Gasa Fluida",     "stretch_h": 20, "stretch_v": 10, "gramaje": "95 g/m²",  "gramaje_num": 95,  "caida": 0.92, "color_base": "#fdf2f8", "precio_m2": 14.50},
    "pano_sastreria":  {"nombre": "Paño / Lana Sastrería",          "stretch_h": 0,  "stretch_v": 0,  "gramaje": "320 g/m²", "gramaje_num": 320, "caida": 0.20, "color_base": "#f8fafc", "precio_m2": 18.00},
}

REGLAS_GRADACION_INDUSTRIAL = {
    "torso": {
        "nombre": "Norma Industrial Torso (Salto 4cm Contorno / 1cm Talle)",
        "nodos": {
            "Escote Centro":   {"dx": 0.0,  "dy": 0.25},
            "Hombro Escote":   {"dx": 0.35, "dy": -0.35},
            "Vértice Hombro":  {"dx": 0.65, "dy": -0.25},
            "Sisa":            {"dx": 1.00, "dy": 0.35},
            "PB":              {"dx": 0.50, "dy": 0.45},
            "Cintura":         {"dx": 1.25, "dy": 1.00},
        }
    },
    "inferior": {
        "nombre": "Norma Industrial Inferior (Salto 4cm Cadera / 1.5cm Largo)",
        "nodos": {
            "Del_Cintura_Costado": {"dx": 1.25, "dy": -0.25},
            "Del_Cadera":          {"dx": 1.00, "dy": 0.30},
            "Del_Ruedo":           {"dx": 0.85, "dy": 1.50},
            "Del_Cintura":         {"dx": 1.25, "dy": -0.25},
            "Del_Gavilan":         {"dx": -0.35,"dy": 0.45},
            "Del_Rodilla":         {"dx": 0.75, "dy": 0.90},
            "Del_Bota":            {"dx": 0.60, "dy": 1.50},
        }
    }
}

GUIA_APRENDIZAJE_CAD = {
    "corpino": {
        "titulo": "Bloque Base de Torso (Metodología C&C)",
        "para_que": "Construye la estructura anatómica superior (delantero y espalda) con balance de talle y traslado de pinza de busto.",
        "cuando": "Base obligatoria para blusas, camisas, vestidos, sacos y tops.",
        "datos": "Contorno de busto, cintura, talle delantero/espalda, ancho de espalda y altura/separación de busto.",
        "errores": "Diferencia de talle negativa o pinza de busto insuficiente en tejidos planos rígidos.",
        "solucion": "Verifica que el Stretch Horizontal sea 0% para tejidos planos y revisa la tabla de Auditoría de Calce."
    },
    "pantalon": {
        "titulo": "Bloque Base de Pantalón Industrial",
        "para_que": "Traza delantero y trasero con línea de aplome central, avance de gavilán y nivelación de entrepierna.",
        "cuando": "Pantalones de vestir, denim, cargo, palazzo, jogger o shorts.",
        "datos": "Contorno de cintura, cadera, altura de tiro y largo total.",
        "errores": "Gavilán muy corto que genera tensión en el tiro o desnivel en entrepierna.",
        "solucion": "Ajusta la Altura de Tiro (Low/Mid/High) y valida la longitud Entrepierna Del ↔ Tras."
    },
    "falda": {
        "titulo": "Bloque Base de Falda Anatómica",
        "para_que": "Construye delantero y trasero con entalle de pinzas de cintura y curva de cadera calibrada.",
        "cuando": "Faldas rectas, lápiz, evasé, línea A o bases inferiores de vestido.",
        "datos": "Contorno de cintura, cadera, altura de cadera y largo de falda.",
        "errores": "Costados desnivelados al aplicar vuelo excesivo sin compensación lateral.",
        "solucion": "Consulta la auditoría Costado Falda Del ↔ Falda Tras en el panel inferior."
    }
}
