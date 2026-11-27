# -*- coding: utf-8 -*-
"""
VektorTex CAD V13 Enterprise — Servidor Modular Principal
Integra el motor geométrico C&C, AI Pattern Recognition Studio, Escalado Industrial,
Simulación 3D paramétrica, Ingeniería de Producción, Gestión Comercial y Seamly2D.
"""
import os
import io
import csv
import json
import zipfile
from flask import Flask, request, jsonify, send_file, render_template
import ezdxf

from core.catalogs import TALLAS_CATALOGO, TEJIDOS_CATALOGO, REGLAS_GRADACION_INDUSTRIAL, GUIA_APRENDIZAJE_CAD
from core.geometry_engine import (
    calcular_indumentaria_completa,
    calcular_escalado_industrial,
    calcular_nesting_estructurado
)
from modules.ai_pattern_studio import analizar_referencia_visual
from modules.production_commerce import calcular_ingenieria_y_costos, generar_xml_seamly2d

app = Flask(__name__)

def generar_resultado_completo(payload):
    linea = payload.get("linea", "dama")
    subtipo = payload.get("subtipo", "corpino")
    medidas = payload.get("medidas", {})
    trans = payload.get("transformaciones", {})
    nodos_offset = payload.get("nodos_offset", {})
    tallas_escalado = payload.get("tallas_escalado", ["XS", "S", "M", "L", "XL"])
    costos_input = payload.get("costos", {})

    res = calcular_indumentaria_completa(medidas, trans, linea, subtipo, nodos_offset)
    ancho_tela = float(trans.get("ancho_tela", 150))
    modo_tela = trans.get("modo_tela", "extendida")

    nesting = calcular_nesting_estructurado(res["piezas"], ancho_tela, modo_tela)
    esc_data = calcular_escalado_industrial(res["piezas"], tallas_escalado)

    tipo_tejido = trans.get("tipo_tejido", "plano_algodon")
    tej_info = TEJIDOS_CATALOGO.get(tipo_tejido, TEJIDOS_CATALOGO["plano_algodon"])

    res["subtipo"] = subtipo
    res["tejido"] = {
        "id": tipo_tejido,
        "nombre": tej_info["nombre"],
        "stretch_h": float(trans.get("stretch_h", tej_info["stretch_h"])),
        "stretch_v": float(trans.get("stretch_v", tej_info["stretch_v"])),
        "gramaje": tej_info["gramaje"],
        "gramaje_num": tej_info["gramaje_num"],
        "caida": tej_info["caida"],
        "color_base": tej_info["color_base"]
    }
    res["nesting"] = nesting
    res["escalado"] = esc_data["nido"]
    res["escalado_vectores"] = esc_data["vectores"]
    res["escalado_tabla"] = esc_data["tabla"]
    res["escalado_auditoria"] = esc_data["auditoria"]

    res["ficha"] = {
        "codigo": f"VT-{linea[:3].upper()}-{subtipo[:3].upper()}-2026",
        "linea": linea.upper(),
        "prenda": subtipo.upper(),
        "tejido": f"{tej_info['nombre']} ({res['tejido']['stretch_h']}% H / {res['tejido']['stretch_v']}% V)",
        "modo_corte": "TELA DOBLADA AL LOMO (2 CAPAS)" if modo_tela == "doblada" else "TELA EXTENDIDA (1 CAPA ABIERTA)",
        "margen_cm": float(trans.get("margen_costura", 1.0)),
        "ancho_tela": ancho_tela,
        "consumo_m2": nesting["consumo_m2"],
        "largo_tendido_cm": nesting["largo_usado"],
        "aprovechamiento_pct": nesting["aprovechamiento_pct"],
        "merma_pct": nesting["merma_pct"],
        "desglose_piezas": [
            {
                "nombre": p["nombre"],
                "ancho_cm": round(p["w"], 1),
                "largo_cm": round(p["h"], 1),
                "margen_cm": p["margen_cm"],
                "instruccion": p["nota"],
                "piquetes": len(p.get("piquetes", []))
            } for p in res["piezas"]
        ]
    }

    res["produccion_comercial"] = calcular_ingenieria_y_costos(res, trans, costos_input)
    return res

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/catalogo_base", methods=["GET"])
def get_catalogo_base():
    return jsonify({
        "tallas": TALLAS_CATALOGO,
        "tejidos": TEJIDOS_CATALOGO,
        "reglas_gradacion": REGLAS_GRADACION_INDUSTRIAL,
        "guia_aprendizaje": GUIA_APRENDIZAJE_CAD
    })

@app.route("/api/trazar", methods=["POST"])
def trazar():
    return jsonify(generar_resultado_completo(request.json))

@app.route("/api/ai_analizar_prenda", methods=["POST"])
def ai_analizar_prenda():
    return jsonify(analizar_referencia_visual(request.json or {}))

@app.route("/api/exportar_dxf", methods=["POST"])
def exportar_dxf():
    payload = request.json
    res = generar_resultado_completo(payload)
    elementos_dibujo = payload.get("elementos_dibujo", [])
    textos_custom = payload.get("textos_custom", {})

    doc = ezdxf.new("R2010")
    msp = doc.modelspace()
    s = 10

    doc.layers.new(name="CORTE_NETO", dxfattribs={"color": 7})
    doc.layers.new(name="ESCALADO_TALLAS", dxfattribs={"color": 4})
    doc.layers.new(name="PIQUETES", dxfattribs={"color": 1})
    doc.layers.new(name="HILO_TELA", dxfattribs={"color": 5})
    doc.layers.new(name="AVIOS_ENTRETELA", dxfattribs={"color": 30})
    doc.layers.new(name="TEXTOS_TEC", dxfattribs={"color": 3})

    for pieza in res["piezas"]:
        pts = pieza["contorno"]
        for i in range(len(pts)):
            p1, p2 = pts[i], pts[(i + 1) % len(pts)]
            msp.add_line((p1[0]*s, -p1[1]*s), (p2[0]*s, -p2[1]*s), dxfattribs={"layer": "CORTE_NETO"})
        for piq in pieza.get("piquetes", []):
            px, py = piq["pt"]
            dx, dy = piq["dir"]
            msp.add_line((px*s, -py*s), ((px + dx*0.6)*s, -(py + dy*0.6)*s), dxfattribs={"layer": "PIQUETES"})
        hilo = pieza.get("hilo")
        if hilo:
            msp.add_line((hilo["p1"][0]*s, -hilo["p1"][1]*s), (hilo["p2"][0]*s, -hilo["p2"][1]*s), dxfattribs={"layer": "HILO_TELA"})

        pid = pieza.get("id_pieza", pieza["nombre"])
        titulo_txt = textos_custom.get(pid, {}).get("titulo", pieza["nombre"])
        nota_txt = textos_custom.get(pid, {}).get("nota", pieza["nota"])
        msp.add_text(f"{titulo_txt} | {nota_txt}", dxfattribs={"layer": "TEXTOS_TEC", "height": 10, "insert": ((pieza["x"] + 2)*s, -(pieza["y"] + 4)*s)})

    for el in elementos_dibujo:
        ex, ey = el["x"]*s, -el["y"]*s
        if el["tipo"] == "entretela":
            w, h = el.get("w", 8)*s, el.get("h", 8)*s
            msp.add_lwpolyline([(ex, ey), (ex+w, ey), (ex+w, ey-h), (ex, ey-h), (ex, ey)], dxfattribs={"layer": "AVIOS_ENTRETELA"})
        else:
            msp.add_circle((ex, ey), radius=8, dxfattribs={"layer": "AVIOS_ENTRETELA"})

    stream = io.StringIO()
    doc.write(stream)
    mem = io.BytesIO()
    mem.write(stream.getvalue().encode("utf-8"))
    mem.seek(0)
    return send_file(mem, as_attachment=True, download_name=f"{res['ficha']['codigo']}.dxf", mimetype="application/dxf")

@app.route("/api/exportar_seamly", methods=["POST"])
def exportar_seamly():
    payload = request.json
    res = generar_resultado_completo(payload)
    xml_str = generar_xml_seamly2d(res, payload.get("medidas", {}))
    mem = io.BytesIO(xml_str.encode("utf-8"))
    mem.seek(0)
    return send_file(mem, as_attachment=True, download_name=f"{res['ficha']['codigo']}.val", mimetype="application/xml")

@app.route("/api/exportar_csv_medidas", methods=["POST"])
def exportar_csv_medidas():
    payload = request.json
    res = generar_resultado_completo(payload)
    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(["Pieza", "XS", "S", "M (Base)", "L", "XL"])
    for r in res["escalado_tabla"]:
        cw.writerow([r["pieza"], r["XS"], r["S"], r["M"], r["L"], r["XL"]])
    mem = io.BytesIO(si.getvalue().encode("utf-8-sig"))
    mem.seek(0)
    return send_file(mem, as_attachment=True, download_name=f"{res['ficha']['codigo']}_Tabla_Tallas.csv", mimetype="text/csv")

@app.route("/api/exportar_paquete_comercial", methods=["POST"])
def exportar_paquete_comercial():
    payload = request.json
    res = generar_resultado_completo(payload)
    codigo = res["ficha"]["codigo"]

    mem_zip = io.BytesIO()
    with zipfile.ZipFile(mem_zip, "w", zipfile.ZIP_DEFLATED) as zf:
        # 1. Proyecto editable .vtex
        zf.writestr(f"{codigo}_Proyecto.vtex", json.dumps(payload, indent=2, ensure_ascii=False))
        # 2. Seamly2D .val
        zf.writestr(f"{codigo}_Seamly2D.val", generar_xml_seamly2d(res, payload.get("medidas", {})))
        # 3. Ficha Técnica y Escandallo Comercial JSON/TXT
        ficha_txt = (
            f"FICHA TÉCNICA INDUSTRIAL Y COMERCIAL — {codigo}"
            f"===================================================="
            f"Línea: {res['ficha']['linea']} | Prenda: {res['ficha']['prenda']}"
            f"Tejido: {res['ficha']['tejido']}"
            f"Consumo Estimado: {res['ficha']['consumo_m2']} m² | Aprovechamiento: {res['ficha']['aprovechamiento_pct']}%"
            f"Costo Unitario Total: ${res['produccion_comercial']['escandallo_comercial']['costo_unitario_total']}"
            f"Precio Venta Sugerido: ${res['produccion_comercial']['escandallo_comercial']['precio_venta_sugerido']}"
        )
        zf.writestr(f"{codigo}_Ficha_Tecnica.txt", ficha_txt)
        # 4. CSV de Escalado
        si = io.StringIO()
        cw = csv.writer(si)
        cw.writerow(["Pieza", "XS", "S", "M", "L", "XL"])
        for r in res["escalado_tabla"]:
            cw.writerow([r["pieza"], r["XS"], r["S"], r["M"], r["L"], r["XL"]])
        zf.writestr(f"{codigo}_Escalado_Tallas.csv", si.getvalue())

    mem_zip.seek(0)
    return send_file(mem_zip, as_attachment=True, download_name=f"{codigo}_Paquete_Comercial.zip", mimetype="application/zip")

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)
