# -*- coding: utf-8 -*-
"""
MÓDULOS 9, 10, 11 y 12: Ingeniería de Producción, Gestión Comercial, Seamly2D (.val) y Exportación Multi-Formato
"""
import xml.etree.ElementTree as ET
from core.catalogs import TEJIDOS_CATALOGO

def calcular_ingenieria_y_costos(res, trans, costos_input=None):
    costos_input = costos_input or {}
    tipo_tejido = trans.get("tipo_tejido", "plano_algodon")
    tej_info = TEJIDOS_CATALOGO.get(tipo_tejido, TEJIDOS_CATALOGO["plano_algodon"])

    consumo_m2 = res["nesting"]["consumo_m2"]
    precio_tela_m2 = float(costos_input.get("precio_tela_m2", tej_info["precio_m2"]))
    costo_tela = round(consumo_m2 * precio_tela_m2, 2)

    num_piezas = len(res["piezas"])
    costo_avios = round(float(costos_input.get("costo_avios", 1.85 + num_piezas * 0.25)), 2)
    minutos_confeccion = int(costos_input.get("minutos_confeccion", 18 + num_piezas * 6))
    tarifa_minuto = float(costos_input.get("tarifa_minuto", 0.22))
    costo_mano_obra = round(minutos_confeccion * tarifa_minuto, 2)
    costos_indirectos = round((costo_tela + costo_mano_obra) * 0.15, 2)

    costo_unitario = round(costo_tela + costo_avios + costo_mano_obra + costos_indirectos, 2)
    margen_deseado = float(costos_input.get("margen_pct", 45.0))
    precio_sugerido = round(costo_unitario / max(0.1, (1.0 - margen_deseado / 100.0)), 2)

    secuencia_operaciones = [
        {"op": "01", "maquina": "Recta 1 Aguja (301)", "operacion": "Unión de pinzas y cortes estructurales", "puntada": "12 PPP", "tiempo_min": 4.5},
        {"op": "02", "maquina": "Overlock 4 Hilos (514)", "operacion": "Cerrado de hombros y costados principales", "puntada": "14 PPP", "tiempo_min": 5.0},
        {"op": "03", "maquina": "Recta + Plancha Vapor", "operacion": "Ensamblaje de cuello / pretina y entretelado", "puntada": "12 PPP", "tiempo_min": 6.5},
        {"op": "04", "maquina": "Overlock + Recta / Collaretera", "operacion": "Pegado de mangas, puños y dobladillos finales", "puntada": "12 PPP", "tiempo_min": 6.0},
        {"op": "05", "maquina": "Ojaladora / Botonadora / Inspección", "operacion": "Avíos finales, limpieza de hilos y control de calidad", "puntada": "Estándar", "tiempo_min": 4.0},
    ]

    return {
        "secuencia_operaciones": secuencia_operaciones,
        "especificaciones_calidad": {
            "tolerancia_costura": "± 0.2 cm",
            "tolerancia_medidas_terminadas": "± 0.5 cm",
            "tipo_hilo": "Poliéster núcleo algodón Tex 27 / Tex 40",
            "aguja_recomendada": "Punta bola SES #75/11 (Punto) / Punta aguda R #80/12 (Plano)"
        },
        "escandallo_comercial": {
            "consumo_tela_m2": consumo_m2,
            "precio_tela_m2": precio_tela_m2,
            "costo_tela": costo_tela,
            "costo_avios": costo_avios,
            "minutos_confeccion": minutos_confeccion,
            "costo_mano_obra": costo_mano_obra,
            "costos_indirectos": costos_indirectos,
            "costo_unitario_total": costo_unitario,
            "margen_utilidad_pct": margen_deseado,
            "precio_venta_sugerido": precio_sugerido,
            "utilidad_neta_unidad": round(precio_sugerido - costo_unitario, 2)
        }
    }

def generar_xml_seamly2d(res, medidas):
    """Genera archivo paramétrico XML compatible con Seamly2D (.val)."""
    root = ET.Element("pattern", version="0.9.0", unit="cm")
    ET.SubElement(root, "version").text = "0.9.0"
    ET.SubElement(root, "unit").text = "cm"

    increments = ET.SubElement(root, "increments")
    for k, v in medidas.items():
        ET.SubElement(increments, "increment", name=f"#{k}", formula=str(v))

    draw = ET.SubElement(root, "draw", name=res["ficha"]["codigo"])
    calculation = ET.SubElement(draw, "calculation")
    pt_id = 1
    for p in res["piezas"]:
        for idx, (x, y) in enumerate(p["contorno"]):
            ET.SubElement(
                calculation, "point",
                id=str(pt_id),
                name=f"{p['id_pieza']}_P{idx+1}",
                type="single",
                x=str(round(x, 3)),
                y=str(round(y, 3))
            )
            pt_id += 1

    return '<?xml version="1.0" encoding="UTF-8"?>' + ET.tostring(root, encoding="unicode")
