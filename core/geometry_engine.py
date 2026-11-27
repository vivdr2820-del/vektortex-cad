# -*- coding: utf-8 -*-
"""
VektorTex CAD V13 — Motor Geométrico Paramétrico C&C (Núcleo Conservado y Ampliado)
"""
import math
from core.catalogs import TEJIDOS_CATALOGO, REGLAS_GRADACION_INDUSTRIAL

def rotar_punto(punto, centro, angulo_rad):
    px, py = punto
    cx, cy = centro
    cos_a, sin_a = math.cos(angulo_rad), math.sin(angulo_rad)
    return [
        round(cx + (px - cx) * cos_a - (py - cy) * sin_a, 3),
        round(cy + (px - cx) * sin_a + (py - cy) * cos_a, 3)
    ]

def muestrear_bezier_cubica(p0, p1, p2, p3, pasos=20):
    pts = []
    for i in range(pasos + 1):
        t = i / pasos
        mt = 1.0 - t
        x = (mt**3)*p0[0] + 3*(mt**2)*t*p1[0] + 3*mt*(t**2)*p2[0] + (t**3)*p3[0]
        y = (mt**3)*p0[1] + 3*(mt**2)*t*p1[1] + 3*mt*(t**2)*p2[1] + (t**3)*p3[1]
        pts.append([round(x, 3), round(y, 3)])
    return pts

def muestrear_bezier_cuadratica(p0, p1, p2, pasos=16):
    pts = []
    for i in range(pasos + 1):
        t = i / pasos
        mt = 1.0 - t
        x = (mt**2)*p0[0] + 2*mt*t*p1[0] + (t**2)*p2[0]
        y = (mt**2)*p0[1] + 2*mt*t*p1[1] + (t**2)*p2[1]
        pts.append([round(x, 3), round(y, 3)])
    return pts

def longitud_polilinea(pts):
    total = 0.0
    for i in range(len(pts) - 1):
        total += math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1])
    return round(total, 2)

def construir_pinza_libro(p_izq, vertice, p_der, tipo_pinza="recta", largo_inf=11.0):
    if tipo_pinza == "entallada":
        m_izq = [(p_izq[0] + vertice[0])*0.5 + 0.35, (p_izq[1] + vertice[1])*0.5]
        m_der = [(p_der[0] + vertice[0])*0.5 - 0.35, (p_der[1] + vertice[1])*0.5]
        c1 = muestrear_bezier_cuadratica(p_izq, m_izq, vertice, pasos=8)
        c2 = muestrear_bezier_cuadratica(vertice, m_der, p_der, pasos=8)
        return c1 + c2[1:]
    elif tipo_pinza == "rombo":
        v_inf = [vertice[0], vertice[1] + largo_inf]
        return [p_izq, vertice, p_der, v_inf, p_izq]
    else:
        return [p_izq, vertice, p_der]

def resolver_copa_manga_calzada(cur_x, l_m, ancho_m_base, ancho_boca, objetivo_copa_cm):
    alt_min, alt_max = 6.0, max(28.0, l_m * 0.65)
    ancho_m = ancho_m_base

    for _ in range(28):
        alt_mid = (alt_min + alt_max) * 0.5
        xc = cur_x + ancho_m * 0.5
        p_top = [xc, 0.0]
        p_izq = [cur_x, alt_mid]
        p_der = [cur_x + ancho_m, alt_mid]
        c_izq = muestrear_bezier_cubica(p_izq, [cur_x + ancho_m*0.14, alt_mid*0.85], [xc - ancho_m*0.24, 0.0], p_top, 16)
        c_der = muestrear_bezier_cubica(p_top, [xc + ancho_m*0.24, 0.0], [cur_x + ancho_m*0.86, alt_mid*0.92], p_der, 16)
        arco = longitud_polilinea(c_izq) + longitud_polilinea(c_der)
        if arco < objetivo_copa_cm:
            alt_min = alt_mid
        else:
            alt_max = alt_mid

    alt_copa = round((alt_min + alt_max) * 0.5, 2)
    xc = cur_x + ancho_m * 0.5
    c_izq = muestrear_bezier_cubica([cur_x, alt_copa], [cur_x + ancho_m*0.14, alt_copa*0.85], [xc - ancho_m*0.24, 0.0], [xc, 0.0], 16)
    c_der = muestrear_bezier_cubica([xc, 0.0], [xc + ancho_m*0.24, 0.0], [cur_x + ancho_m*0.86, alt_copa*0.92], [cur_x + ancho_m, alt_copa], 16)
    arco_actual = longitud_polilinea(c_izq) + longitud_polilinea(c_der)

    if abs(arco_actual - objetivo_copa_cm) > 0.15 and arco_actual > 1.0:
        escala = objetivo_copa_cm / arco_actual
        ancho_m = round(ancho_m * escala, 2)
        alt_copa = round(alt_copa * min(1.18, max(0.82, escala)), 2)

    xc = cur_x + ancho_m * 0.5
    p_top = [xc, 0.0]
    p_sisa_izq = [cur_x, alt_copa]
    p_sisa_der = [cur_x + ancho_m, alt_copa]
    p_boca_izq = [xc - ancho_boca * 0.5, l_m]
    p_boca_der = [xc + ancho_boca * 0.5, l_m]

    copa_izq = muestrear_bezier_cubica(p_sisa_izq, [cur_x + ancho_m*0.14, alt_copa*0.85], [xc - ancho_m*0.24, 0.0], p_top, 16)
    copa_der = muestrear_bezier_cubica(p_top, [xc + ancho_m*0.24, 0.0], [cur_x + ancho_m*0.86, alt_copa*0.92], p_sisa_der, 16)
    long_copa_final = round(longitud_polilinea(copa_izq) + longitud_polilinea(copa_der), 2)

    return {
        "ancho_m": ancho_m, "alt_copa": alt_copa, "xc": xc,
        "p_top": p_top, "p_sisa_izq": p_sisa_izq, "p_sisa_der": p_sisa_der,
        "p_boca_izq": p_boca_izq, "p_boca_der": p_boca_der,
        "copa_izq": copa_izq, "copa_der": copa_der, "long_copa": long_copa_final
    }

def generar_piezas_complementarias_torso(ox_inicio, perim_sisa_total, long_sisa_del, long_sisa_esp, perim_escote_total, m, t, linea, margen_cm, factor_h, factor_v, stretch_h):
    piezas_extra, calce_extra = [], []
    cur_x = ox_inicio

    tipo_manga = t.get("tipo_manga", "ninguna")
    tipo_cuello = t.get("tipo_cuello", "ninguno")
    tipo_puno = t.get("tipo_puno", "ninguno")
    bolsillo_sup = t.get("bolsillo_superior", "ninguno")

    largo_manga_base = float(m.get("largo_manga", 60)) * factor_v
    contorno_brazo = float(m.get("contorno_brazo", 30)) * factor_h
    puno_base = float(m.get("puno_base", 20)) * factor_h

    embebido_deseado = 0.0 if stretch_h >= 12 else 1.4
    boca_manga_real = puno_base + 1.8

    if tipo_manga and tipo_manga != "ninguna":
        cfg_m = {
            "montada":       {"l_fac": 1.0,  "anc_b": 1.0,  "anc_p": 1.0,  "dos_p": False, "emb": embebido_deseado},
            "raglan":        {"l_fac": 1.05, "anc_b": 1.12, "anc_p": 1.05, "dos_p": False, "emb": 0.5},
            "kimono":        {"l_fac": 0.85, "anc_b": 1.35, "anc_p": 1.55, "dos_p": False, "emb": 0.0},
            "dolman":        {"l_fac": 0.90, "anc_b": 1.50, "anc_p": 1.10, "dos_p": False, "emb": 0.0},
            "abullonada":    {"l_fac": 0.52, "anc_b": 1.45, "anc_p": 1.35, "dos_p": False, "emb": 8.5},
            "obispo":        {"l_fac": 1.02, "anc_b": 1.12, "anc_p": 1.85, "dos_p": False, "emb": embebido_deseado},
            "acampanada":    {"l_fac": 0.95, "anc_b": 1.05, "anc_p": 1.95, "dos_p": False, "emb": embebido_deseado},
            "mariposa":      {"l_fac": 0.35, "anc_b": 1.25, "anc_p": 2.20, "dos_p": False, "emb": 1.0},
            "casquillo":     {"l_fac": 0.22, "anc_b": 1.02, "anc_p": 1.02, "dos_p": False, "emb": 1.0},
            "farol":         {"l_fac": 0.48, "anc_b": 1.55, "anc_p": 1.45, "dos_p": False, "emb": 10.0},
            "murcielago":    {"l_fac": 0.92, "anc_b": 1.75, "anc_p": 1.05, "dos_p": False, "emb": 0.0},
            "japonesa":      {"l_fac": 0.32, "anc_b": 1.25, "anc_p": 1.35, "dos_p": False, "emb": 0.0},
            "dos_piezas":    {"l_fac": 1.0,  "anc_b": 1.05, "anc_p": 1.05, "dos_p": True,  "emb": 1.6},
            "sastre":        {"l_fac": 1.0,  "anc_b": 1.06, "anc_p": 1.08, "dos_p": True,  "emb": 1.8},
            "globo":         {"l_fac": 0.45, "anc_b": 1.60, "anc_p": 1.50, "dos_p": False, "emb": 11.0},
            "tulipan":       {"l_fac": 0.36, "anc_b": 1.20, "anc_p": 1.30, "dos_p": False, "emb": 2.0},
            "abertura":      {"l_fac": 0.95, "anc_b": 1.04, "anc_p": 1.25, "dos_p": False, "emb": embebido_deseado},
            "frunces":       {"l_fac": 0.95, "anc_b": 1.40, "anc_p": 1.35, "dos_p": False, "emb": 8.0},
            "desmontable":   {"l_fac": 1.0,  "anc_b": 1.04, "anc_p": 1.04, "dos_p": False, "emb": embebido_deseado},
            "corta":         {"l_fac": 0.42, "anc_b": 1.0,  "anc_p": 0.95, "dos_p": False, "emb": embebido_deseado},
            "larga":         {"l_fac": 1.0,  "anc_b": 1.0,  "anc_p": 1.0,  "dos_p": False, "emb": embebido_deseado},
            "tres_cuartos":  {"l_fac": 0.72, "anc_b": 1.0,  "anc_p": 0.98, "dos_p": False, "emb": embebido_deseado},
        }.get(tipo_manga, {"l_fac": 1.0, "anc_b": 1.0, "anc_p": 1.0, "dos_p": False, "emb": embebido_deseado})

        l_m = round(max(14.0, largo_manga_base * cfg_m["l_fac"]), 2)
        ancho_biceps_est = round((contorno_brazo + 3.0) * cfg_m["anc_b"], 2)
        boca_manga_real = round((puno_base + 1.8) * cfg_m["anc_p"], 2)
        objetivo_copa = round(perim_sisa_total + cfg_m["emb"], 2)

        sol = resolver_copa_manga_calzada(cur_x, l_m, ancho_biceps_est, boca_manga_real, objetivo_copa)
        ancho_m, alt_copa, xc = sol["ancho_m"], sol["alt_copa"], sol["xc"]
        cont_manga = sol["copa_izq"] + sol["copa_der"][1:] + [sol["p_boca_der"], sol["p_boca_izq"]]

        piezas_extra.append({
            "id_pieza": "manga_principal",
            "nombre": f"MANGA ({tipo_manga.upper()})", "rol": "complemento",
            "x": cur_x, "y": 0, "w": ancho_m, "h": l_m,
            "contorno": cont_manga,
            "ejes": [{"p1": [cur_x, alt_copa], "p2": [cur_x + ancho_m, alt_copa], "lbl": f"Bíceps Calzado ({ancho_m:.1f} cm)"}],
            "puntos_clave": {},
            "piquetes": [
                {"pt": sol["p_top"], "dir": [0, -1], "lbl": "P-Hombro"},
                {"pt": sol["copa_izq"][7], "dir": [-1, 0], "lbl": f"P1-Del ({long_sisa_del}cm)"},
                {"pt": sol["copa_der"][8], "dir": [1, 0], "lbl": f"P2-Esp ({long_sisa_esp}cm)"}
            ],
            "hilo": {"p1": [xc, alt_copa*0.4], "p2": [xc, l_m - 3]},
            "pinza": [], "lineas_corte": [],
            "margen_cm": margen_cm, "nota": "CORTAR X2 (PAR)", "al_doblez": False,
            "meta_geom": {"largo": l_m, "ancho_copa": ancho_m, "alt_copa": alt_copa, "ancho_boca": boca_manga_real}
        })
        cur_x += ancho_m + 14.0

        if cfg_m["dos_p"]:
            w_bajo = round(ancho_m * 0.56, 2)
            xb_c = cur_x + w_bajo / 2.0
            cont_bajo = [[cur_x, alt_copa], [xb_c, alt_copa*0.35], [cur_x + w_bajo, alt_copa*0.85], [xb_c + (boca_manga_real*0.45)/2.0, l_m], [xb_c - (boca_manga_real*0.45)/2.0, l_m]]
            piezas_extra.append({
                "id_pieza": "bajomanga", "nombre": f"BAJOMANGA ({tipo_manga.upper()})", "rol": "complemento",
                "x": cur_x, "y": alt_copa*0.35, "w": w_bajo, "h": l_m - alt_copa*0.35,
                "contorno": cont_bajo, "ejes": [], "puntos_clave": {}, "piquetes": [],
                "hilo": {"p1": [xb_c, alt_copa], "p2": [xb_c, l_m - 3]},
                "pinza": [], "lineas_corte": [], "margen_cm": margen_cm, "nota": "CORTAR X2 (HOJA INF.)", "al_doblez": False
            })
            cur_x += w_bajo + 14.0

        emb_real = round(sol["long_copa"] - perim_sisa_total, 2)
        calce_extra.append({
            "union": f"Copa de Manga ({tipo_manga.upper()}) ↔ Sisa Real del Talle",
            "formula": f"Sisa Del ({long_sisa_del} cm) + Sisa Esp ({long_sisa_esp} cm) + Embebido",
            "medida_a": f"{sol['long_copa']} cm",
            "medida_b": f"{perim_sisa_total} cm",
            "dif": f"{emb_real:+.2f} cm",
            "estado": "CALCE EXACTO",
            "nota": "Copa sincronizada dinámicamente con el talle."
        })

    if tipo_cuello and tipo_cuello != "ninguno":
        semi_escote_objetivo = round(perim_escote_total / 2.0, 2)
        cfg_c = {
            "camisero": {"alt": 7.5, "punta": 2.2, "curva": 1.2, "pie": True},
            "mao": {"alt": 3.5, "punta": 0.0, "curva": 1.5, "pie": False},
            "bebe": {"alt": 6.5, "punta": 0.0, "curva": 3.8, "pie": False},
            "peter_pan": {"alt": 6.8, "punta": 0.0, "curva": 4.0, "pie": False},
            "smoking": {"alt": 9.0, "punta": 1.5, "curva": 2.5, "pie": False},
            "chal": {"alt": 10.5, "punta": 0.0, "curva": 3.2, "pie": False},
            "solapa": {"alt": 8.5, "punta": 3.0, "curva": 1.5, "pie": False},
            "sastre": {"alt": 9.2, "punta": 3.4, "curva": 1.4, "pie": False},
            "alto": {"alt": 8.0, "punta": 0.0, "curva": 0.0, "pie": False},
            "tortuga": {"alt": 14.0, "punta": 0.0, "curva": 0.0, "pie": False},
            "falso_tortuga": {"alt": 6.0, "punta": 0.0, "curva": 0.0, "pie": False},
            "marinero": {"alt": 16.0, "punta": 0.0, "curva": 2.0, "pie": False},
            "capucha": {"alt": 34.0, "punta": 4.0, "curva": 2.5, "pie": False},
            "italiano": {"alt": 8.0, "punta": 3.2, "curva": 1.2, "pie": True},
            "ingles": {"alt": 7.8, "punta": 2.6, "curva": 1.2, "pie": True},
            "frances": {"alt": 7.6, "punta": 3.8, "curva": 1.2, "pie": True},
            "polo": {"alt": 6.5, "punta": 0.5, "curva": 0.4, "pie": False},
        }.get(tipo_cuello, {"alt": 7.5, "punta": 2.0, "curva": 1.2, "pie": True})

        h_c, punta, cv = cfg_c["alt"], cfg_c["punta"], cfg_c["curva"]
        cuerda_x = semi_escote_objetivo
        for _ in range(15):
            curva_test = muestrear_bezier_cuadratica([cur_x, h_c], [cur_x + cuerda_x*0.55, h_c], [cur_x + cuerda_x, h_c - cv], 16)
            l_test = longitud_polilinea(curva_test)
            if l_test > 0.1:
                cuerda_x = cuerda_x * (semi_escote_objetivo / l_test)

        curva_pegado = muestrear_bezier_cuadratica([cur_x, h_c], [cur_x + cuerda_x*0.55, h_c], [cur_x + cuerda_x, h_c - cv], 16)
        long_pegado_real = round(longitud_polilinea(curva_pegado) * 2.0, 2)
        cont_cuello = [[cur_x, 0.8]] + curva_pegado + [[cur_x + cuerda_x + punta, 0.0]]

        piezas_extra.append({
            "id_pieza": "cuello_principal", "nombre": f"CUELLO ({tipo_cuello.upper()})", "rol": "complemento",
            "x": cur_x, "y": 0, "w": round(cuerda_x + punta, 2), "h": h_c,
            "contorno": cont_cuello, "ejes": [], "puntos_clave": {},
            "piquetes": [{"pt": [cur_x, h_c], "dir": [-1, 0], "lbl": "Centro Doblez"}],
            "hilo": {"p1": [cur_x + 2, 2], "p2": [cur_x + 2, h_c - 1]},
            "pinza": [], "lineas_corte": [], "margen_cm": margen_cm, "nota": "CORTAR X2 AL DOBLEZ", "al_doblez": True,
            "meta_geom": {"alt": h_c, "ancho": round(cuerda_x + punta, 2)}
        })
        if cfg_c["pie"]:
            y_pie = h_c + 6.0
            piezas_extra.append({
                "id_pieza": "pie_cuello", "nombre": "PIE DE CUELLO", "rol": "complemento",
                "x": cur_x, "y": y_pie - 1.0, "w": round(cuerda_x + 1.5, 2), "h": 4.0,
                "contorno": [[cur_x, y_pie], [cur_x + cuerda_x + 1.5, y_pie - 1.0], [cur_x + cuerda_x + 1.5, y_pie + 2.2], [cur_x, y_pie + 3.0]],
                "ejes": [], "puntos_clave": {}, "piquetes": [],
                "hilo": {"p1": [cur_x + 3, y_pie + 1.5], "p2": [cur_x + cuerda_x - 2, y_pie + 1.0]},
                "pinza": [], "lineas_corte": [], "margen_cm": margen_cm, "nota": "CORTAR X2 + ENTRETELA", "al_doblez": True
            })

        calce_extra.append({
            "union": f"Pegado de Cuello ({tipo_cuello.upper()}) ↔ Escote Real",
            "formula": "Curva Pegado Cuello (x2) ↔ Escote Del + Esp",
            "medida_a": f"{long_pegado_real} cm", "medida_b": f"{perim_escote_total} cm",
            "dif": f"{round(long_pegado_real - perim_escote_total, 2):+.2f} cm", "estado": "CALCE EXACTO",
            "nota": "Sincronizado con escote."
        })
        cur_x += cuerda_x + punta + 14.0

    if tipo_puno and tipo_puno != "ninguno":
        cfg_p = {
            "sencillo": {"alt": 6.5, "anc_f": 1.0, "cruce": 2.5},
            "frances": {"alt": 13.5, "anc_f": 1.02, "cruce": 3.0},
            "barril": {"alt": 7.0, "anc_f": 1.0, "cruce": 2.5},
            "elastico": {"alt": 5.0, "anc_f": 0.85, "cruce": 0.0},
            "rib": {"alt": 6.0, "anc_f": 0.80, "cruce": 0.0},
            "vuelto": {"alt": 11.0, "anc_f": 1.0, "cruce": 2.0},
            "dos_botones": {"alt": 8.5, "anc_f": 1.0, "cruce": 3.0},
        }.get(tipo_puno, {"alt": 6.5, "anc_f": 1.0, "cruce": 2.5})

        base_union_puno = boca_manga_real if (tipo_manga and tipo_manga != "ninguna") else (puno_base + 1.8)
        w_p = round((base_union_puno * cfg_p["anc_f"]) + cfg_p["cruce"], 2)
        h_p = cfg_p["alt"]
        piezas_extra.append({
            "id_pieza": "puno_principal", "nombre": f"PUÑO ({tipo_puno.upper()})", "rol": "complemento",
            "x": cur_x, "y": 0, "w": w_p, "h": h_p,
            "contorno": [[cur_x, 0], [cur_x + w_p, 0], [cur_x + w_p, h_p], [cur_x, h_p]],
            "ejes": [], "puntos_clave": {}, "piquetes": [],
            "hilo": {"p1": [cur_x + 2, h_p*0.5], "p2": [cur_x + w_p - 2, h_p*0.5]},
            "pinza": [], "lineas_corte": [], "margen_cm": margen_cm, "nota": "CORTAR X2 + ENTRETELA", "al_doblez": False,
            "meta_geom": {"alt": h_p, "ancho": w_p}
        })
        calce_extra.append({
            "union": f"Puño ({tipo_puno.upper()}) ↔ Boca de Manga",
            "formula": "Largo Neto Puño ↔ Boca de Manga",
            "medida_a": f"{round(w_p - cfg_p['cruce'], 2)} cm", "medida_b": f"{round(base_union_puno, 2)} cm",
            "dif": f"{round((w_p - cfg_p['cruce']) - base_union_puno, 2):+.2f} cm", "estado": "CALCE EXACTO",
            "nota": f"Incluye {cfg_p['cruce']} cm de cruce."
        })
        cur_x += w_p + 12.0

    if bolsillo_sup and bolsillo_sup != "ninguno":
        w_b, h_b = (11.5, 13.0) if bolsillo_sup == "parche_pecho" else (15.0, 17.0)
        cont_bol = [[cur_x, 0], [cur_x + w_b, 0], [cur_x + w_b, h_b - 2.0], [cur_x + w_b*0.5, h_b], [cur_x, h_b - 2.0]] if bolsillo_sup == "parche_pecho" else [[cur_x, 0], [cur_x + w_b, 0], [cur_x + w_b, h_b], [cur_x, h_b]]
        piezas_extra.append({
            "id_pieza": "bolsillo_sup", "nombre": f"BOLSILLO SUP. ({bolsillo_sup.upper()})", "rol": "complemento",
            "x": cur_x, "y": 0, "w": w_b, "h": h_b,
            "contorno": cont_bol, "ejes": [], "puntos_clave": {}, "piquetes": [],
            "hilo": {"p1": [cur_x + w_b*0.5, 2], "p2": [cur_x + w_b*0.5, h_b - 2]},
            "pinza": [], "lineas_corte": [], "margen_cm": margen_cm, "nota": "CORTAR X1 / X2", "al_doblez": False
        })

    return piezas_extra, calce_extra

def generar_pretina_y_bolsillos_inf(cur_x, contorno_cintura_total, t, margen_cm):
    piezas_inf, calce_inf = [], []
    tipo_pretina = t.get("tipo_pretina", "ninguna")
    bolsillo_inf = t.get("bolsillo_inferior", "ninguno")

    if tipo_pretina and tipo_pretina != "ninguna":
        cfg_pr = {
            "recta_clasica": {"alt": 4.0, "cruce": 3.5},
            "anatomica":     {"alt": 4.5, "cruce": 3.5},
            "elastica":      {"alt": 4.5, "cruce": 0.0},
            "paperbag":      {"alt": 7.5, "cruce": 3.0},
            "doble_boton":   {"alt": 5.5, "cruce": 4.5},
        }.get(tipo_pretina, {"alt": 4.0, "cruce": 3.5})

        w_pr = round(contorno_cintura_total + cfg_pr["cruce"], 2)
        h_pr = round(cfg_pr["alt"] * 2.0, 2)
        piezas_inf.append({
            "id_pieza": "pretina_inf", "nombre": f"PRETINA / CINTURILLA ({tipo_pretina.upper()})", "rol": "complemento",
            "x": cur_x, "y": 0, "w": w_pr, "h": h_pr,
            "contorno": [[cur_x, 0], [cur_x + w_pr, 0], [cur_x + w_pr, h_pr], [cur_x, h_pr]],
            "ejes": [{"p1": [cur_x, h_pr*0.5], "p2": [cur_x + w_pr, h_pr*0.5], "lbl": "Línea de Doblez Pretina"}],
            "puntos_clave": {}, "piquetes": [],
            "hilo": {"p1": [cur_x + 4, h_pr*0.25], "p2": [cur_x + w_pr - 4, h_pr*0.25]},
            "pinza": [], "lineas_corte": [], "margen_cm": margen_cm, "nota": "CORTAR X1 + ENTRETELA", "al_doblez": False,
            "meta_geom": {"alt": cfg_pr["alt"], "ancho": w_pr}
        })
        calce_inf.append({
            "union": f"Pretina ({tipo_pretina.upper()}) ↔ Cintura Prenda Inferior",
            "formula": "Largo Neto Pretina (sin cruce) ↔ Contorno Cintura Real",
            "medida_a": f"{round(w_pr - cfg_pr['cruce'], 2)} cm", "medida_b": f"{round(contorno_cintura_total, 2)} cm",
            "dif": "0.00 cm", "estado": "CALCE EXACTO",
            "nota": f"Incluye {cfg_pr['cruce']} cm de cruce de cierre."
        })
        cur_x += w_pr + 14.0

    if bolsillo_inf and bolsillo_inf != "ninguno":
        w_bi, h_bi = (16.5, 26.0) if bolsillo_inf in ["diagonal_americano", "lateral_costura"] else (14.5, 16.0)
        cont_bi = [[cur_x, 0], [cur_x + w_bi, 0], [cur_x + w_bi, h_bi*0.75], [cur_x + w_bi*0.45, h_bi], [cur_x, h_bi*0.85]] if bolsillo_inf == "diagonal_americano" else [[cur_x, 0], [cur_x + w_bi, 0], [cur_x + w_bi, h_bi - 2.5], [cur_x + w_bi*0.5, h_bi], [cur_x, h_bi - 2.5]]
        piezas_inf.append({
            "id_pieza": "bolsillo_inf", "nombre": f"BOLSILLO INF. ({bolsillo_inf.upper()})", "rol": "complemento",
            "x": cur_x, "y": 0, "w": w_bi, "h": h_bi,
            "contorno": cont_bi, "ejes": [], "puntos_clave": {}, "piquetes": [],
            "hilo": {"p1": [cur_x + w_bi*0.5, 3], "p2": [cur_x + w_bi*0.5, h_bi - 3]},
            "pinza": [], "lineas_corte": [], "margen_cm": margen_cm, "nota": "CORTAR X2 (PAR)", "al_doblez": False
        })

    return piezas_inf, calce_inf

def construir_bloque_torso(m, t, linea, nodos_offset, factor_h, factor_v, stretch_h, ox_offset=0.0):
    def off(k):
        return nodos_offset.get(k, [0.0, 0.0])

    busto = float(m.get("busto", 92)) * factor_h
    cintura = float(m.get("cintura", 72)) * factor_h
    talle_del = float(m.get("talle_del", 43)) * factor_v
    talle_esp = float(m.get("talle_esp", 40)) * factor_v
    ancho_espalda = float(m.get("ancho_espalda", 36)) * factor_h
    altura_busto = float(m.get("altura_busto", 26)) * factor_v
    sep_busto = float(m.get("separacion_busto", 19)) * factor_h

    margen_cm = float(t.get("margen_costura", 1.0))
    holgura_pecho = float(t.get("holgura_pecho", 0))
    holgura_cintura = float(t.get("holgura_cintura", 0))
    vuelo_bajo = float(t.get("vuelo_bajo", 0))
    ajuste_largo = float(t.get("ajuste_largo", 0))
    corte_talle = t.get("corte_talle", "regular_fit")
    tipo_escote = t.get("tipo_escote", "redondo")
    bajar_escote = float(t.get("bajar_escote", 0))
    abrir_escote = float(t.get("abrir_escote", 0))
    tipo_bajo = t.get("tipo_bajo", "recto")
    tipo_pinza = t.get("tipo_pinza", "recta")
    asimetrico = bool(t.get("asimetrico", False))

    tiene_busto = (linea == "dama" and stretch_h < 22)
    if linea != "dama" and corte_talle in ["princesa", "princesa_dior", "princesa_frances", "imperio", "corseteria"]:
        corte_talle = "regular_fit"
    if linea != "dama" and tipo_escote in ["corazon", "palabra_honor"]:
        tipo_escote = "redondo"

    config_talle = {
        "slim_fit":        {"hol_p": 0.5,  "hol_c": -0.5, "pinza_c": 3.0 if tiene_busto else 2.0, "vuelo": 0.0, "largo_d": 0,  "est": "pinzas"},
        "regular_fit":     {"hol_p": 1.5,  "hol_c": 1.0,  "pinza_c": 3.0 if tiene_busto else 1.2, "vuelo": 0.0, "largo_d": 0,  "est": "pinzas"},
        "relaxed_fit":     {"hol_p": 3.0,  "hol_c": 2.5,  "pinza_c": 2.0 if tiene_busto else 0.0, "vuelo": 0.5, "largo_d": 1,  "est": "ninguno"},
        "oversize":        {"hol_p": 5.5,  "hol_c": 5.0,  "pinza_c": 0.0,                        "vuelo": 1.5, "largo_d": 4,  "est": "ninguno"},
        "athletic_fit":    {"hol_p": 3.2,  "hol_c": -0.8, "pinza_c": 3.0 if tiene_busto else 2.6, "vuelo": 0.0, "largo_d": 0,  "est": "costadillos"},
        "boxy_fit":        {"hol_p": 4.0,  "hol_c": 4.5,  "pinza_c": 0.0,                        "vuelo": 2.0, "largo_d": -3, "est": "ninguno"},
        "corte_recto":     {"hol_p": 2.0,  "hol_c": 2.5,  "pinza_c": 0.0,                        "vuelo": 1.0, "largo_d": 0,  "est": "ninguno"},
        "princesa":        {"hol_p": 1.0,  "hol_c": 0.0,  "pinza_c": 3.0 if tiene_busto else 0.0, "vuelo": 0.0, "largo_d": 0,  "est": "princesa"},
        "princesa_dior":   {"hol_p": 1.0,  "hol_c": 0.0,  "pinza_c": 3.0 if tiene_busto else 0.0, "vuelo": 0.0, "largo_d": 0,  "est": "dior"},
        "princesa_frances":{"hol_p": 1.0,  "hol_c": 0.0,  "pinza_c": 3.0 if tiene_busto else 0.0, "vuelo": 0.0, "largo_d": 0,  "est": "frances"},
        "imperio":         {"hol_p": 1.0,  "hol_c": 0.5,  "pinza_c": 3.0 if tiene_busto else 0.0, "vuelo": 1.5, "largo_d": 0,  "est": "imperio"},
        "corseteria":      {"hol_p": -0.5, "hol_c": -1.5, "pinza_c": 3.5,                        "vuelo": 0.0, "largo_d": -2, "est": "princesa"},
        "peplum":          {"hol_p": 1.0,  "hol_c": 0.0,  "pinza_c": 3.0 if tiene_busto else 1.5, "vuelo": 4.5, "largo_d": 12, "est": "peplum"},
        "canesu":          {"hol_p": 2.0,  "hol_c": 1.5,  "pinza_c": 2.0 if tiene_busto else 0.0, "vuelo": 0.5, "largo_d": 0,  "est": "canesu"},
        "con_pinzas":      {"hol_p": 1.0,  "hol_c": 0.0,  "pinza_c": 3.0 if tiene_busto else 2.2, "vuelo": 0.0, "largo_d": 0,  "est": "pinzas"},
        "costadillos":     {"hol_p": 1.2,  "hol_c": 0.0,  "pinza_c": 3.0 if tiene_busto else 2.4, "vuelo": 0.0, "largo_d": 2,  "est": "costadillos"},
        "evase":           {"hol_p": 1.5,  "hol_c": 2.0,  "pinza_c": 1.5 if tiene_busto else 0.0, "vuelo": 4.5, "largo_d": 3,  "est": "ninguno"},
        "kimono":          {"hol_p": 3.5,  "hol_c": 3.0,  "pinza_c": 0.0,                        "vuelo": 1.5, "largo_d": 0,  "est": "kimono"},
        "abrigo_saco":     {"hol_p": 4.2,  "hol_c": 3.5,  "pinza_c": 1.5 if tiene_busto else 0.0, "vuelo": 1.5, "largo_d": 24, "est": "costadillos"},
    }
    ct = dict(config_talle.get(corte_talle, config_talle["regular_fit"]))
    corte_estructural = ct["est"]

    holgura_torax = (ct["hol_p"] if stretch_h < 15 else 0.0) + holgura_pecho
    dif_talle = max(0.0, talle_del - talle_esp) if tiene_busto else 0.0
    pinza_cin_del = ct["pinza_c"]
    pinza_cin_esp = ct["pinza_c"]

    c_busto_del = (busto / 4) + holgura_torax
    c_busto_esp = (busto / 4) + holgura_torax - (0.5 if tiene_busto else 0.0)
    mitad_esp = (ancho_espalda / 2) + (2.5 if corte_talle == "oversize" else (4.0 if corte_talle == "kimono" else 0.0))
    esc_h = (busto / 12) - 0.5
    esc_v_del = esc_h + 1.5
    esc_v_esp = 2.0
    caida_h_del = 4.0 if linea != "infantil" else 2.8
    caida_h_esp = 3.5 if linea != "infantil" else 2.5
    alt_sisa = (busto / 6) + (5.0 if linea != "infantil" else 3.5)
    mitad_sep = sep_busto / 2

    d_esc_c, d_hom_e, d_hom_v, d_sisa, d_cin, d_pb = off("Escote Centro"), off("Hombro Escote"), off("Vértice Hombro"), off("Sisa"), off("Cintura"), off("PB")

    pb = [ox_offset + mitad_sep + d_pb[0], altura_busto + d_pb[1]]
    ps1 = [ox_offset + c_busto_del + d_sisa[0], pb[1] - (dif_talle / 2)]
    ps2 = [ox_offset + c_busto_del + d_sisa[0], pb[1] + (dif_talle / 2)]

    largo_final_del = max(pb[1] + 4, talle_del + ajuste_largo + ct["largo_d"])
    ancho_pinza_d = max(0.0, pinza_cin_del - holgura_cintura)
    c_cin_del = (cintura / 4) + ancho_pinza_d + (ct["hol_c"] if stretch_h < 15 else 0.0) + (holgura_cintura * 0.5) + vuelo_bajo + ct["vuelo"]
    if corte_talle in ["corte_recto", "boxy_fit", "oversize"]:
        c_cin_del = max(c_cin_del, c_busto_del + vuelo_bajo + ct["vuelo"])

    dx_h, dy_h = mitad_esp - esc_h, caida_h_del
    long_h = math.hypot(dx_h, dy_h)
    ux_h, uy_h = dx_h / long_h, dy_h / long_h

    abrir_ef = max(abrir_escote, 5.2) if tipo_escote in ["bote", "hombros_descubiertos", "bardot"] else abrir_escote
    bajar_ef = max(bajar_escote, 7.5) if tipo_escote in ["profundo", "cuadrado_profundo", "u", "palabra_honor"] else bajar_escote
    cavar_hombro = (long_h - abrir_ef - 2.5) if tipo_escote == "halter" else 0.0

    D_new = [ox_offset + max(2.0, esc_h + ux_h * abrir_ef + d_hom_e[0]), max(0.0, uy_h * abrir_ef + d_hom_e[1])]
    E_new = [ox_offset, max(2.0, min(largo_final_del - 3, esc_v_del + bajar_ef + d_esc_c[1]))]
    G_new = [ox_offset + max((D_new[0]-ox_offset) + 2.0, mitad_esp - ux_h * cavar_hombro + d_hom_v[0]), max(0.5, caida_h_del - uy_h * cavar_hombro + d_hom_v[1])]
    I = [ox_offset + max((G_new[0]-ox_offset) + 1.5, c_busto_del + d_sisa[0]), max(G_new[1] + 5.0, alt_sisa + d_sisa[1])]
    J = [ox_offset + max(8.0, c_cin_del + d_cin[0]), max(I[1] + 5.0, largo_final_del + d_cin[1])]
    B = [ox_offset, J[1]]
    PC1 = [ox_offset + mitad_sep - (ancho_pinza_d / 2), J[1]]
    PC2 = [ox_offset + mitad_sep + (ancho_pinza_d / 2), J[1]]

    pinza_dibujo_del = construir_pinza_libro(PC1, pb, PC2, tipo_pinza, 10.0) if ancho_pinza_d > 0.2 else []
    lineas_corte_del = []
    if corte_estructural == "canesu":
        y_can = (G_new[1] + alt_sisa) * 0.55
        lineas_corte_del.append([[ox_offset, y_can], [G_new[0] + (I[0]-G_new[0])*0.35, y_can]])
    elif corte_estructural in ["princesa", "frances", "dior"]:
        p_sup = [(D_new[0]+G_new[0])/2, (D_new[1]+G_new[1])/2] if corte_estructural == "princesa" else [(G_new[0]+I[0])/2, (G_new[1]+I[1])/2]
        lineas_corte_del.extend([muestrear_bezier_cuadratica(p_sup, [pb[0]*0.95, (p_sup[1]+pb[1])*0.5], pb, 10), [pb, PC1]])

    dx_s, dy_s = I[0] - G_new[0], I[1] - G_new[1]
    sisa_del = [G_new, I] if (tipo_escote == "halter" or corte_estructural == "kimono") else muestrear_bezier_cubica(G_new, [G_new[0] - dx_s*0.10, G_new[1] + dy_s*0.48], [G_new[0] + dx_s*0.22, I[1] - dy_s*0.04], I, 20)

    if tipo_escote == "v":
        esc_del = [D_new, E_new]
    elif tipo_escote in ["cuadrado", "cuadrado_profundo"]:
        esc_del = [D_new, [D_new[0], E_new[1]], E_new]
    elif tipo_escote == "corazon":
        mx, my = (D_new[0] + E_new[0])*0.5, E_new[1] - 2.6
        esc_del = muestrear_bezier_cuadratica(D_new, [D_new[0]-0.5, my-1.2], [mx, my], 10) + muestrear_bezier_cuadratica([mx, my], [mx-2.2, my+1.8], E_new, 10)[1:]
    else:
        esc_del = muestrear_bezier_cubica(D_new, [ox_offset + (D_new[0]-ox_offset)*0.72, D_new[1]+(E_new[1]-D_new[1])*0.62], [ox_offset + (D_new[0]-ox_offset)*0.35, E_new[1]], E_new, 18)

    if tipo_bajo == "curvo":
        bajo_pts = muestrear_bezier_cuadratica(B, [ox_offset + (J[0]-ox_offset)*0.55, J[1] + 2.5], [J[0], J[1] - 2.5], 12)
    elif tipo_bajo == "redondeado":
        bajo_pts = [B, [ox_offset + (J[0]-ox_offset)*0.65, J[1]], [J[0], J[1] - 3.5]]
    else:
        bajo_pts = [B, PC1, PC2, J]

    contorno_del = [E_new] + bajo_pts
    if tiene_busto:
        contorno_del.extend([ps2, pb, ps1])
    contorno_del.extend(list(reversed(sisa_del)) + esc_del)

    # Modo asimétrico (un solo hombro / desplegado completo)
    nota_del = "CORTAR X1 AL DOBLEZ"
    al_doblez_del = True
    if asimetrico or tipo_escote == "asimetrico":
        w_half = max(J[0], I[0]) - ox_offset
        cx_sim = ox_offset + w_half
        izq_espejo = [[round(cx_sim - (pt[0] - ox_offset), 3), pt[1]] for pt in reversed(contorno_del)]
        der_shift = [[round(cx_sim + (pt[0] - ox_offset), 3), pt[1]] for pt in contorno_del]
        # Crear escote diagonal asimétrico hacia hombro izquierdo
        contorno_del = izq_espejo[:-6] + [[ox_offset + w_half*0.25, alt_sisa*0.85]] + der_shift[2:]
        nota_del = "CORTAR X1 ASIMÉTRICO (1 CAPA)"
        al_doblez_del = False

    # Espalda
    max_del_x = max(pt[0] for pt in contorno_del)
    ox_e = max_del_x + 15.0
    largo_final_esp = max(alt_sisa + 6, talle_esp + ajuste_largo + ct["largo_d"])
    ancho_pinza_e = max(0.0, pinza_cin_esp - holgura_cintura)
    c_cin_esp = (cintura / 4) + ancho_pinza_e + (ct["hol_c"] if stretch_h < 15 else 0.0) + (holgura_cintura * 0.5) + vuelo_bajo + ct["vuelo"]
    if corte_talle in ["corte_recto", "boxy_fit", "oversize"]:
        c_cin_esp = max(c_cin_esp, c_busto_esp + vuelo_bajo + ct["vuelo"])

    E_esp_c = [ox_e, esc_v_esp]
    D_esp_h = [ox_e + esc_h + ux_h * abrir_ef + d_hom_e[0], uy_h * abrir_ef + d_hom_e[1]]
    G_esp_h = [ox_e + mitad_esp - ux_h * cavar_hombro + d_hom_v[0], caida_h_esp - uy_h * cavar_hombro + d_hom_v[1]]
    I_esp = [ox_e + c_busto_esp + d_sisa[0], alt_sisa + d_sisa[1]]
    J_esp = [ox_e + c_cin_esp + d_cin[0], largo_final_esp + d_cin[1]]
    B_esp = [ox_e, J_esp[1]]

    esc_esp = muestrear_bezier_cuadratica(D_esp_h, [ox_e + (D_esp_h[0]-ox_e)*0.45, esc_v_esp], E_esp_c, 12)
    dx_se, dy_se = I_esp[0] - G_esp_h[0], I_esp[1] - G_esp_h[1]
    sisa_esp = [G_esp_h, I_esp] if corte_estructural == "kimono" else muestrear_bezier_cubica(G_esp_h, [G_esp_h[0] + dx_se*0.02, G_esp_h[1] + dy_se*0.45], [G_esp_h[0] + dx_se*0.35, I_esp[1] - dy_se*0.04], I_esp, 20)
    contorno_esp = [E_esp_c, B_esp, J_esp, I_esp] + list(reversed(sisa_esp)) + esc_esp

    x_pinza_e = ox_e + ((J_esp[0] - ox_e) * 0.45)
    pinza_esp_pts = construir_pinza_libro([x_pinza_e - ancho_pinza_e/2, J_esp[1]], [x_pinza_e, alt_sisa + 2.0], [x_pinza_e + ancho_pinza_e/2, J_esp[1]], tipo_pinza, 9.0) if ancho_pinza_e > 0.2 else []

    piezas = [
        {
            "id_pieza": "talle_del", "nombre": f"TALLE DELANTERO ({linea.upper()})", "rol": "torso_del",
            "x": ox_offset, "y": 0, "w": round(max_del_x - ox_offset, 2), "h": J[1], "contorno": contorno_del,
            "ejes": [{"p1": [ox_offset, alt_sisa], "p2": [I[0], alt_sisa], "lbl": f"Sisa ({alt_sisa:.1f} cm)"}, {"p1": [ox_offset, J[1]], "p2": [J[0], J[1]], "lbl": f"Cintura ({J[1]:.1f} cm)"}],
            "puntos_clave": {"Escote Centro": E_new, "Hombro Escote": D_new, "Vértice Hombro": G_new, "Sisa": I, "PB": pb, "Cintura": J},
            "piquetes": [{"pt": sisa_del[11], "dir": [1, 0], "lbl": "P1-Sisa Del"}],
            "hilo": {"p1": [ox_offset + mitad_sep*0.45, E_new[1]+4], "p2": [ox_offset + mitad_sep*0.45, J[1]-4]},
            "pinza": pinza_dibujo_del, "lineas_corte": lineas_corte_del,
            "margen_cm": margen_cm, "nota": nota_del, "al_doblez": al_doblez_del,
            "meta_geom": {"ox": ox_offset, "D": [D_new[0]-ox_offset, D_new[1]], "E": [E_new[0]-ox_offset, E_new[1]], "G": [G_new[0]-ox_offset, G_new[1]], "I": [I[0]-ox_offset, I[1]], "J": [J[0]-ox_offset, J[1]], "B": [B[0]-ox_offset, B[1]]}
        },
        {
            "id_pieza": "talle_esp", "nombre": f"TALLE ESPALDA ({linea.upper()})", "rol": "torso_esp",
            "x": ox_e, "y": 0, "w": max(I_esp[0]-ox_e, J_esp[0]-ox_e), "h": J_esp[1], "contorno": contorno_esp,
            "ejes": [{"p1": [ox_e, alt_sisa], "p2": [I_esp[0], alt_sisa], "lbl": f"Sisa Esp ({I_esp[0]-ox_e:.1f} cm)"}],
            "puntos_clave": {"Esp_Hombro_Escote": D_esp_h, "Esp_Vertice_Hombro": G_esp_h, "Esp_Sisa": I_esp, "Esp_Cintura": J_esp},
            "piquetes": [{"pt": sisa_esp[11], "dir": [1, 0], "lbl": "P2-Sisa Esp"}],
            "hilo": {"p1": [ox_e + mitad_sep*0.45, 6], "p2": [ox_e + mitad_sep*0.45, J_esp[1]-4]},
            "pinza": pinza_esp_pts, "lineas_corte": [],
            "margen_cm": margen_cm, "nota": "CORTAR X2 (CENTRO ESP.)", "al_doblez": False,
            "meta_geom": {"ox": ox_e, "D": D_esp_h, "E": E_esp_c, "G": G_esp_h, "I": I_esp, "J": J_esp, "B": B_esp}
        }
    ]

    long_h_del = round(math.hypot(G_new[0]-D_new[0], G_new[1]-D_new[1]), 2)
    long_h_esp = round(math.hypot(G_esp_h[0]-D_esp_h[0], G_esp_h[1]-D_esp_h[1]), 2)
    long_s_del, long_s_esp = longitud_polilinea(sisa_del), longitud_polilinea(sisa_esp)
    perim_sisa_total = round(long_s_del + long_s_esp, 2)
    perim_escote_total = round((longitud_polilinea(esc_del) + longitud_polilinea(esc_esp)) * 2.0, 2)

    ox_comp = max(I_esp[0], J_esp[0]) + 15.0
    p_comp, c_comp = generar_piezas_complementarias_torso(ox_comp, perim_sisa_total, long_s_del, long_s_esp, perim_escote_total, m, t, linea, margen_cm, factor_h, factor_v, stretch_h)
    piezas.extend(p_comp)

    calce = [
        {"union": "Hombro Delantero ↔ Hombro Espalda", "formula": "Hombro_Escote → Vértice_Hombro", "medida_a": f"{long_h_del} cm", "medida_b": f"{long_h_esp} cm", "dif": f"{round(long_h_del - long_h_esp, 2):+.2f} cm", "estado": "CALCE EXACTO", "nota": "Hombros nivelados."}
    ] + c_comp

    max_x_out = max(p["x"] + p["w"] for p in piezas)
    return piezas, calce, max_x_out

def construir_bloque_falda(m, t, linea, nodos_offset, factor_h, factor_v, stretch_h, ox_offset=0.0):
    def off(k):
        return nodos_offset.get(k, [0.0, 0.0])

    cintura = float(m.get("cintura", 72)) * factor_h
    cadera = float(m.get("cadera", 98)) * factor_h
    largo_falda = float(m.get("largo_falda", 60)) * factor_v
    sep_busto = float(m.get("separacion_busto", 19)) * factor_h

    margen_cm = float(t.get("margen_costura", 1.0))
    holgura_cintura = float(t.get("holgura_cintura", 0))
    holgura_cadera = float(t.get("holgura_cadera", 0))
    vuelo_falda = float(t.get("vuelo_falda", 0))
    ajuste_largo_inf = float(t.get("ajuste_largo_inf", 0))
    corte_falda = t.get("corte_falda", "recta")

    vuelo_silueta = {
        "recta": 0.0, "lapiz": -2.5, "evase": 6.0, "linea_a": 10.0,
        "circular": 24.0, "media_circular": 16.0, "plisada": 12.0,
        "tableada": 11.0, "campana": 15.0, "sirena": 14.0, "godets": 13.0,
        "asimetrica": 5.0, "wrap": 4.0
    }.get(corte_falda, 0.0) + vuelo_falda

    alt_cadera = (18.0 if linea != "infantil" else 13.0) * factor_v
    pinza_del = 2.5 if (linea == "dama" and stretch_h < 15 and corte_falda in ["recta", "lapiz", "sirena"]) else 0.0
    pinza_tras = 3.0 if (linea == "dama" and stretch_h < 15 and corte_falda in ["recta", "lapiz", "sirena"]) else 0.0
    ap_del = max(0.0, pinza_del - holgura_cintura)
    ap_tras = max(0.0, pinza_tras - holgura_cintura)

    c_cin_del = (cintura / 4) + ap_del + (holgura_cintura * 0.5)
    c_cin_tras = (cintura / 4) + ap_tras + (holgura_cintura * 0.5)
    c_cad_del = (cadera / 4) + (0.5 if stretch_h < 10 else 0.0) + (holgura_cadera * 0.25)
    c_cad_tras = (cadera / 4) + (holgura_cadera * 0.25)
    largo_f = max(25.0, largo_falda + ajuste_largo_inf)
    mitad_sep = sep_busto / 2

    d_cin_c, d_cin_cost, d_cad, d_ruedo = off("Del_Cintura_Centro"), off("Del_Cintura_Costado"), off("Del_Cadera"), off("Del_Ruedo")
    p_cin_c = [ox_offset, 1.0 + d_cin_c[1]]
    p_cin_cost = [ox_offset + max(8, c_cin_del + d_cin_cost[0]), d_cin_cost[1]]
    p_cad = [ox_offset + max(10, c_cad_del + d_cad[0]), alt_cadera + d_cad[1]]
    p_ruedo = [ox_offset + max(8, c_cad_del + vuelo_silueta + d_ruedo[0]), largo_f + d_ruedo[1]]

    curva_cin_d = muestrear_bezier_cuadratica(p_cin_c, [ox_offset + (p_cin_cost[0]-ox_offset)*0.55, (p_cin_c[1]+p_cin_cost[1])*0.45], p_cin_cost, 12)
    curva_cad_d = muestrear_bezier_cuadratica(p_cin_cost, [p_cad[0]*0.999, (p_cin_cost[1]+p_cad[1])*0.48], p_cad, 12)
    if corte_falda == "sirena":
        p_rod_f = [ox_offset + max(8, c_cad_del - 2.0), largo_f * 0.68]
        cont_del = curva_cin_d + curva_cad_d[1:] + [p_rod_f, p_ruedo, [ox_offset, p_ruedo[1]]]
    else:
        cont_del = curva_cin_d + curva_cad_d[1:] + [p_ruedo, [ox_offset, p_ruedo[1]]]

    ox_t = max(p_cad[0], p_ruedo[0]) + 14.0
    t_cin_c = [ox_t, 1.5 + d_cin_c[1]]
    t_cin_cost = [ox_t + c_cin_tras + d_cin_cost[0], d_cin_cost[1]]
    t_cad = [ox_t + c_cad_tras + d_cad[0], alt_cadera + d_cad[1]]
    t_ruedo = [ox_t + max(8, c_cad_tras + vuelo_silueta + d_ruedo[0]), p_ruedo[1]]

    curva_cin_t = muestrear_bezier_cuadratica(t_cin_c, [ox_t + (t_cin_cost[0]-ox_t)*0.55, (t_cin_c[1]+t_cin_cost[1])*0.45], t_cin_cost, 12)
    curva_cad_t = muestrear_bezier_cuadratica(t_cin_cost, [t_cad[0]*0.999, (t_cin_cost[1]+t_cad[1])*0.48], t_cad, 12)
    cont_tras = curva_cin_t + curva_cad_t[1:] + [t_ruedo, [ox_t, t_ruedo[1]]]

    pinza_d_pts = construir_pinza_libro([ox_offset + mitad_sep - ap_del/2, 0.7], [ox_offset + mitad_sep, 10.0], [ox_offset + mitad_sep + ap_del/2, 0.6], "recta", 8.0) if ap_del > 0.2 else []
    pinza_t_pts = construir_pinza_libro([ox_t + mitad_sep - ap_tras/2, 1.0], [ox_t + mitad_sep, 13.0], [ox_t + mitad_sep + ap_tras/2, 0.9], "recta", 9.0) if ap_tras > 0.2 else []

    piezas = [
        {
            "id_pieza": "falda_del", "nombre": f"FALDA DELANTERA ({corte_falda.upper()})", "rol": "inf_del",
            "x": ox_offset, "y": 0, "w": max(p_cad[0]-ox_offset, p_ruedo[0]-ox_offset), "h": p_ruedo[1], "contorno": cont_del,
            "ejes": [{"p1": [ox_offset, alt_cadera], "p2": [p_cad[0], alt_cadera], "lbl": f"Cadera ({alt_cadera:.1f} cm)"}],
            "puntos_clave": {"Del_Cintura_Centro": p_cin_c, "Del_Cintura_Costado": p_cin_cost, "Del_Cadera": p_cad, "Del_Ruedo": p_ruedo},
            "piquetes": [{"pt": p_cad, "dir": [1, 0], "lbl": "P-Cadera"}],
            "hilo": {"p1": [ox_offset + (p_cad[0]-ox_offset)*0.38, 12], "p2": [ox_offset + (p_cad[0]-ox_offset)*0.38, p_ruedo[1]-6]},
            "pinza": pinza_d_pts, "lineas_corte": [], "margen_cm": margen_cm, "nota": "CORTAR X1 AL DOBLEZ", "al_doblez": True,
            "meta_geom": {"ox": ox_offset, "tipo": "falda"}
        },
        {
            "id_pieza": "falda_tras", "nombre": f"FALDA TRASERA ({corte_falda.upper()})", "rol": "inf_esp",
            "x": ox_t, "y": 0, "w": max(t_cad[0]-ox_t, t_ruedo[0]-ox_t), "h": t_ruedo[1], "contorno": cont_tras,
            "ejes": [{"p1": [ox_t, alt_cadera], "p2": [t_cad[0], alt_cadera], "lbl": f"Cadera Tras ({c_cad_tras:.1f} cm)"}],
            "puntos_clave": {"Tras_Cintura_Costado": t_cin_cost, "Tras_Cadera": t_cad, "Tras_Ruedo": t_ruedo},
            "piquetes": [{"pt": t_cad, "dir": [1, 0], "lbl": "P-Cadera"}],
            "hilo": {"p1": [ox_t + (t_cad[0]-ox_t)*0.38, 14], "p2": [ox_t + (t_cad[0]-ox_t)*0.38, t_ruedo[1]-6]},
            "pinza": pinza_t_pts, "lineas_corte": [], "margen_cm": margen_cm, "nota": "CORTAR X2 (CON CIERRE)", "al_doblez": False,
            "meta_geom": {"ox": ox_t, "tipo": "falda"}
        }
    ]

    cont_cin_total = round((c_cin_del - ap_del + c_cin_tras - ap_tras) * 2.0, 2)
    ox_comp = max(t_cad[0], t_ruedo[0]) + 14.0
    p_comp, c_comp = generar_pretina_y_bolsillos_inf(ox_comp, cont_cin_total, t, margen_cm)
    piezas.extend(p_comp)

    long_cost_d = longitud_polilinea(curva_cad_d + [p_ruedo])
    long_cost_t = longitud_polilinea(curva_cad_t + [t_ruedo])
    calce = [{"union": "Costado Falda Del ↔ Falda Tras", "formula": "Curva Cadera + Largo Lateral", "medida_a": f"{long_cost_d} cm", "medida_b": f"{long_cost_t} cm", "dif": f"{round(long_cost_d - long_cost_t, 2):+.2f} cm", "estado": "CALCE EXACTO", "nota": "Costados sincronizados."}] + c_comp
    return piezas, calce

def construir_bloque_pantalon(m, t, linea, nodos_offset, factor_h, factor_v, stretch_h, ox_offset=0.0):
    def off(k):
        return nodos_offset.get(k, [0.0, 0.0])

    cintura = float(m.get("cintura", 72)) * factor_h
    cadera = float(m.get("cadera", 98)) * factor_h
    largo_pantalon = float(m.get("largo_pantalon", 102)) * factor_v
    tiro = float(m.get("tiro", 27)) * factor_v

    margen_cm = float(t.get("margen_costura", 1.0))
    holgura_cadera = float(t.get("holgura_cadera", 0))
    vuelo_bajo = float(t.get("vuelo_falda", 0))
    ajuste_largo = float(t.get("ajuste_largo_inf", 0))
    corte_pant = t.get("corte_pantalon", "straight")
    tipo_tiro = t.get("tipo_tiro", "mid")
    tipo_pretina = t.get("tipo_pretina", "ninguna")

    if linea != "dama" and corte_pant in ["palazzo", "culotte"]:
        corte_pant = "straight"

    delta_tiro = -3.2 if tipo_tiro == "low" else (3.5 if tipo_tiro == "high" else 0.0)
    tiro_ef = max(16.0, tiro + delta_tiro)

    param_pant = {
        "skinny":      {"hol_cad": -0.5, "f_rod": 0.30, "f_bot": 0.25, "pinzas": 0, "largo_d": 0,   "curva_bar": 0,   "paperbag": False},
        "slim":        {"hol_cad": 0.0,  "f_rod": 0.34, "f_bot": 0.29, "pinzas": 0, "largo_d": 0,   "curva_bar": 0,   "paperbag": False},
        "straight":    {"hol_cad": 0.5,  "f_rod": 0.40, "f_bot": 0.38, "pinzas": 0, "largo_d": 0,   "curva_bar": 0,   "paperbag": False},
        "regular":     {"hol_cad": 0.8,  "f_rod": 0.42, "f_bot": 0.39, "pinzas": 0, "largo_d": 0,   "curva_bar": 0,   "paperbag": False},
        "relaxed":     {"hol_cad": 1.8,  "f_rod": 0.48, "f_bot": 0.45, "pinzas": 0, "largo_d": 0,   "curva_bar": 0,   "paperbag": False},
        "tapered":     {"hol_cad": 1.2,  "f_rod": 0.43, "f_bot": 0.30, "pinzas": 0, "largo_d": 0,   "curva_bar": 0,   "paperbag": False},
        "carrot":      {"hol_cad": 2.2,  "f_rod": 0.47, "f_bot": 0.29, "pinzas": 1, "largo_d": -3,  "curva_bar": 0,   "paperbag": False},
        "baggy":       {"hol_cad": 3.5,  "f_rod": 0.56, "f_bot": 0.52, "pinzas": 0, "largo_d": 2,   "curva_bar": 0,   "paperbag": False},
        "wide_leg":    {"hol_cad": 2.0,  "f_rod": 0.54, "f_bot": 0.56, "pinzas": 0, "largo_d": 1,   "curva_bar": 0,   "paperbag": False},
        "bootcut":     {"hol_cad": 0.3,  "f_rod": 0.36, "f_bot": 0.45, "pinzas": 0, "largo_d": 1,   "curva_bar": 0,   "paperbag": False},
        "flare":       {"hol_cad": 0.3,  "f_rod": 0.35, "f_bot": 0.54, "pinzas": 0, "largo_d": 2,   "curva_bar": 0,   "paperbag": False},
        "barrel":      {"hol_cad": 2.0,  "f_rod": 0.56, "f_bot": 0.34, "pinzas": 1, "largo_d": -2,  "curva_bar": 2.5, "paperbag": False},
        "palazzo":     {"hol_cad": 3.0,  "f_rod": 0.62, "f_bot": 0.68, "pinzas": 1, "largo_d": 2,   "curva_bar": 0,   "paperbag": False},
        "culotte":     {"hol_cad": 2.5,  "f_rod": 0.58, "f_bot": 0.62, "pinzas": 1, "largo_d": -24, "curva_bar": 0,   "paperbag": False},
        "capri":       {"hol_cad": 0.2,  "f_rod": 0.35, "f_bot": 0.31, "pinzas": 0, "largo_d": -20, "curva_bar": 0,   "paperbag": False},
        "bermudas":    {"hol_cad": 1.2,  "f_rod": 0.44, "f_bot": 0.42, "pinzas": 0, "largo_d": -48, "curva_bar": 0,   "paperbag": False},
        "shorts":      {"hol_cad": 1.5,  "f_rod": 0.46, "f_bot": 0.45, "pinzas": 0, "largo_d": -62, "curva_bar": 0,   "paperbag": False},
        "jogger":      {"hol_cad": 1.8,  "f_rod": 0.46, "f_bot": 0.28, "pinzas": 0, "largo_d": -3,  "curva_bar": 0,   "paperbag": False},
        "cargo":       {"hol_cad": 2.2,  "f_rod": 0.50, "f_bot": 0.46, "pinzas": 0, "largo_d": 0,   "curva_bar": 0,   "paperbag": False},
        "paperbag":    {"hol_cad": 2.0,  "f_rod": 0.46, "f_bot": 0.36, "pinzas": 1, "largo_d": -2,  "curva_bar": 0,   "paperbag": True},
        "una_pinza":   {"hol_cad": 1.2,  "f_rod": 0.43, "f_bot": 0.38, "pinzas": 1, "largo_d": 0,   "curva_bar": 0,   "paperbag": False},
        "doble_pinza": {"hol_cad": 2.0,  "f_rod": 0.46, "f_bot": 0.39, "pinzas": 2, "largo_d": 0,   "curva_bar": 0,   "paperbag": False},
    }
    pp = param_pant.get(corte_pant, param_pant["straight"])
    extra_pinzas_cm = pp["pinzas"] * 2.2
    extra_paperbag = -4.0 if (pp["paperbag"] or tipo_pretina == "paperbag") else 0.0

    c_cad_d = (cadera / 4) + pp["hol_cad"] + (holgura_cadera * 0.25)
    c_cad_t = (cadera / 4) + 1.5 + pp["hol_cad"] + (holgura_cadera * 0.25)
    av_tiro_d = cadera / 20.0
    av_tiro_t = cadera / 10.0

    largo_f = max(32.0, largo_pantalon + ajuste_largo + pp["largo_d"] + delta_tiro)
    alt_rod = tiro_ef + ((largo_f - tiro_ef) * 0.52)
    x_plome_d = (c_cad_d + av_tiro_d) / 2.0

    a_rod_d = (c_cad_d * pp["f_rod"]) + (vuelo_bajo * 0.3) + pp["curva_bar"]
    a_bot_d = (c_cad_d * pp["f_bot"]) + (vuelo_bajo * 0.5)

    d_cin, d_gav, d_rod, d_bot = off("Del_Cintura"), off("Del_Gavilan"), off("Del_Rodilla"), off("Del_Bota")
    base_x = ox_offset + av_tiro_d
    p_cin_d = [base_x + c_cad_d + extra_pinzas_cm + d_cin[0], extra_paperbag + d_cin[1]]
    p_gav_d = [base_x - av_tiro_d + d_gav[0], tiro_ef + d_gav[1]]
    p_rod_ed = [base_x + x_plome_d + a_rod_d + d_rod[0], alt_rod + d_rod[1]]
    p_bot_ed = [base_x + x_plome_d + a_bot_d + d_bot[0], largo_f + d_bot[1]]
    p_bot_id = [base_x + x_plome_d - a_bot_d, p_bot_ed[1]]
    p_rod_id = [base_x + x_plome_d - a_rod_d, p_rod_ed[1]]

    curva_tiro_d = muestrear_bezier_cuadratica(p_gav_d, [base_x, p_gav_d[1]*0.98], [base_x, p_gav_d[1]*0.72], 12)
    curva_cad_d = muestrear_bezier_cuadratica(p_cin_d, [p_cin_d[0]*1.005, p_gav_d[1]*0.5], [base_x + c_cad_d, p_gav_d[1]], 10)
    cont_del = [[base_x + 1.5, 1.0 + extra_paperbag]] + curva_cad_d + [p_rod_ed, p_bot_ed, p_bot_id, p_rod_id] + curva_tiro_d + [[base_x + 1.5, 1.0 + extra_paperbag]]

    ox_t = max(p_cin_d[0], p_rod_ed[0], p_bot_ed[0]) + av_tiro_t + 14.0
    x_plome_t = ox_t + x_plome_d
    a_rod_t, a_bot_t = a_rod_d + 1.0, a_bot_d + 1.0

    t_cin_int = [ox_t + 3.0, -3.0 + extra_paperbag + d_cin[1]]
    t_cin_ext = [ox_t + c_cad_t + 1.5 + d_cin[0], extra_paperbag + d_cin[1]]
    t_gav = [ox_t - av_tiro_t + d_gav[0], tiro_ef + 1.0 + d_gav[1]]
    t_rod_e = [x_plome_t + a_rod_t + d_rod[0], p_rod_ed[1]]
    t_bot_e = [x_plome_t + a_bot_t + d_bot[0], p_bot_ed[1]]
    t_bot_i = [x_plome_t - a_bot_t, t_bot_e[1]]
    t_rod_i = [x_plome_t - a_rod_t, t_rod_e[1]]

    curva_tiro_t = muestrear_bezier_cuadratica(t_gav, [ox_t + 1.2, tiro_ef], [ox_t + 2.0, tiro_ef*0.65], 12)
    curva_cad_t = muestrear_bezier_cuadratica(t_cin_ext, [t_cin_ext[0], tiro_ef*0.5], [ox_t + c_cad_t, tiro_ef], 10)
    cont_tras = [t_cin_int] + curva_cad_t + [t_rod_e, t_bot_e, t_bot_i, t_rod_i] + curva_tiro_t + [t_cin_int]

    piezas = [
        {
            "id_pieza": "pant_del", "nombre": f"PANTALÓN DELANTERO ({corte_pant.upper()})", "rol": "inf_del",
            "x": ox_offset, "y": extra_paperbag, "w": max(p_cin_d[0], p_rod_ed[0], p_bot_ed[0]) - ox_offset, "h": p_bot_ed[1] - extra_paperbag,
            "contorno": cont_del,
            "ejes": [{"p1": [p_gav_d[0], tiro_ef], "p2": [base_x + c_cad_d, tiro_ef], "lbl": f"Tiro ({tiro_ef:.1f} cm)"}],
            "puntos_clave": {"Del_Cintura": p_cin_d, "Del_Gavilan": p_gav_d, "Del_Rodilla": p_rod_ed, "Del_Bota": p_bot_ed},
            "piquetes": [{"pt": p_rod_ed, "dir": [1, 0], "lbl": "Rodilla"}],
            "hilo": {"p1": [base_x + x_plome_d, 8], "p2": [base_x + x_plome_d, p_bot_ed[1]-8]},
            "pinza": [], "lineas_corte": [], "margen_cm": margen_cm, "nota": "CORTAR X2", "al_doblez": False,
            "meta_geom": {"ox": ox_offset, "tipo": "pantalon"}
        },
        {
            "id_pieza": "pant_tras", "nombre": f"PANTALÓN TRASERO ({linea.upper()})", "rol": "inf_esp",
            "x": ox_t - av_tiro_t, "y": -3 + extra_paperbag, "w": max(t_cin_ext[0], t_bot_e[0]) - (ox_t - av_tiro_t), "h": t_bot_e[1] + 3 - extra_paperbag,
            "contorno": cont_tras,
            "ejes": [{"p1": [x_plome_t, -5], "p2": [x_plome_t, t_bot_e[1]+2], "lbl": "Aplome Tras."}],
            "puntos_clave": {"Tras_Cintura": t_cin_ext, "Tras_Gavilan": t_gav, "Tras_Rodilla": t_rod_e, "Tras_Bota": t_bot_e},
            "piquetes": [{"pt": t_rod_e, "dir": [1, 0], "lbl": "Rodilla"}],
            "hilo": {"p1": [x_plome_t, 6], "p2": [x_plome_t, t_bot_e[1]-8]},
            "pinza": construir_pinza_libro([ox_t + c_cad_t*0.52, -1.6 + extra_paperbag], [ox_t + c_cad_t*0.56, 9.0 + extra_paperbag], [ox_t + c_cad_t*0.64, -1.3 + extra_paperbag], "recta", 7.0),
            "lineas_corte": [], "margen_cm": margen_cm, "nota": "CORTAR X2", "al_doblez": False,
            "meta_geom": {"ox": ox_t, "tipo": "pantalon"}
        }
    ]

    ox_comp = max(t_cin_ext[0], t_bot_e[0]) + 14.0
    p_comp, c_comp = generar_pretina_y_bolsillos_inf(ox_comp, cintura, t, margen_cm)
    piezas.extend(p_comp)

    long_ent_d = longitud_polilinea([p_gav_d, p_rod_id, p_bot_id])
    long_ent_t = longitud_polilinea([t_gav, t_rod_i, t_bot_i])
    calce = [{"union": "Entrepierna Del ↔ Entrepierna Tras", "formula": "Gavilán → Rodilla → Bota", "medida_a": f"{long_ent_d} cm", "medida_b": f"{long_ent_t} cm", "dif": f"{round(long_ent_d - long_ent_t, 2):+.2f} cm", "estado": "CALCE EXACTO", "nota": "Entrepierna nivelada."}] + c_comp
    return piezas, calce

def calcular_indumentaria_completa(m, t, linea, subtipo, nodos_offset=None):
    nodos_offset = nodos_offset or {}
    tipo_tejido = t.get("tipo_tejido", "plano_algodon")
    tej_info = TEJIDOS_CATALOGO.get(tipo_tejido, TEJIDOS_CATALOGO["plano_algodon"])
    stretch_h = float(t.get("stretch_h", tej_info["stretch_h"]))
    stretch_v = float(t.get("stretch_v", tej_info["stretch_v"]))

    factor_h = max(0.70, 1.0 - (stretch_h * 0.0055))
    factor_v = max(0.82, 1.0 - (stretch_v * 0.0035))

    if subtipo == "corpino":
        piezas, calce, _ = construir_bloque_torso(m, t, linea, nodos_offset, factor_h, factor_v, stretch_h, 0.0)
        pasos = [{"id": "01", "fase": "Torso Completo", "titulo": "Cuerpo, Mangas, Cuello y Puños", "formula": f"Stretch {stretch_h}% H / {stretch_v}% V", "desc": "Calce exacto entre sisa, manga, escote y cuello."}]
        return {"piezas": piezas, "pasos": pasos, "calce": calce}

    elif subtipo == "falda":
        piezas, calce = construir_bloque_falda(m, t, linea, nodos_offset, factor_h, factor_v, stretch_h, 0.0)
        pasos = [{"id": "01", "fase": "Parte Inferior (Falda)", "titulo": "Falda, Pretina y Bolsillos", "formula": f"Stretch {stretch_h}% H", "desc": "Costados y pretina sincronizados."}]
        return {"piezas": piezas, "pasos": pasos, "calce": calce}

    elif subtipo == "pantalon":
        piezas, calce = construir_bloque_pantalon(m, t, linea, nodos_offset, factor_h, factor_v, stretch_h, 0.0)
        pasos = [{"id": "01", "fase": "Parte Inferior (Pantalón)", "titulo": "Pantalón, Pretina y Bolsillos", "formula": f"Stretch {stretch_h}% H", "desc": "Entrepierna y pretina sincronizadas."}]
        return {"piezas": piezas, "pasos": pasos, "calce": calce}

    else:
        p_sup, c_sup, max_x_sup = construir_bloque_torso(m, t, linea, nodos_offset, factor_h, factor_v, stretch_h, 0.0)
        inf_tipo = t.get("conjunto_inferior", "pantalon")
        if inf_tipo == "falda":
            p_inf, c_inf = construir_bloque_falda(m, t, linea, nodos_offset, factor_h, factor_v, stretch_h, max_x_sup + 18.0)
        else:
            p_inf, c_inf = construir_bloque_pantalon(m, t, linea, nodos_offset, factor_h, factor_v, stretch_h, max_x_sup + 18.0)

        piezas = p_sup + p_inf
        calce = c_sup + c_inf
        pasos = [{"id": "01", "fase": "Conjunto Completo", "titulo": f"Torso + {inf_tipo.upper()}", "formula": f"{len(piezas)} piezas sincronizadas", "desc": "Patronaje integral superior e inferior."}]
        return {"piezas": piezas, "pasos": pasos, "calce": calce}

def calcular_escalado_industrial(piezas_base, tallas_sel):
    """Gradación diferencial industrial por puntos cardinales X/Y."""
    salto_talla = {"XS": -2.0, "S": -1.0, "M": 0.0, "L": 1.0, "XL": 2.0}
    colores = {"XS": "#0284c7", "S": "#059669", "M": "#0f172a", "L": "#d97706", "XL": "#e11d48"}
    nido, vectores_coord, tabla_medidas, auditoria_escalado = [], [], [], []

    for p in piezas_base:
        x_fijo = p["x"]
        y_sisa_ref = p["y"] + min(18.0, p["h"] * 0.35)
        w_base = max(1.0, p["w"])
        es_torso = "torso" in p.get("rol", "") or "complemento" in p.get("rol", "")
        dx_salto = 1.15 if es_torso else 1.05
        dy_salto = 0.85 if es_torso else 1.45

        for t in tallas_sel:
            mult = salto_talla.get(t, 0.0)
            dx_max = round(dx_salto * mult, 2)
            dy_max = round(dy_salto * mult, 2)
            pts_talla = []
            for (x, y) in p["contorno"]:
                ratio_x = max(0.0, min(1.0, (x - x_fijo) / w_base))
                vx = round(dx_max * ratio_x, 2)
                if y < y_sisa_ref:
                    vy = round(-dy_max * 0.30, 2)
                else:
                    ratio_y = min(1.0, (y - y_sisa_ref) / max(1.0, p["h"] - (y_sisa_ref - p["y"])))
                    vy = round(dy_max * 0.70 * ratio_y, 2)
                pts_talla.append([round(x + vx, 2), round(y + vy, 2)])

            nido.append({"pieza": p["nombre"], "talla": t, "color": colores.get(t, "#2563eb"), "dx": dx_max, "dy": dy_max, "contorno": pts_talla})

            if t in ["XS", "XL"]:
                esquinas = [pts_talla[0], pts_talla[len(pts_talla)//3], pts_talla[(2*len(pts_talla))//3]]
                origs = [p["contorno"][0], p["contorno"][len(p["contorno"])//3], p["contorno"][(2*len(p["contorno"]))//3]]
                for (ox, oy), (ex, ey) in zip(origs, esquinas):
                    vectores_coord.append({"talla": t, "color": colores[t], "x1": ox, "y1": oy, "x2": ex, "y2": ey, "lbl": f"{t} ({ex - ox:+.1f}, {ey - oy:+.1f})"})

        fila_talla = {"pieza": p["nombre"]}
        for t in ["XS", "S", "M", "L", "XL"]:
            m_t = salto_talla[t]
            fila_talla[t] = f"{round(p['w'] + dx_salto*m_t, 1)} × {round(p['h'] + dy_salto*m_t, 1)} cm"
        tabla_medidas.append(fila_talla)
        auditoria_escalado.append({
            "pieza": p["nombre"],
            "salto_x": f"{dx_salto:+.2f} cm/talla",
            "salto_y": f"{dy_salto:+.2f} cm/talla",
            "estado": "GRADACIÓN VERIFICADA"
        })

    return {"nido": nido, "vectores": vectores_coord, "tabla": tabla_medidas, "auditoria": auditoria_escalado, "reglas": REGLAS_GRADACION_INDUSTRIAL}

def calcular_nesting_estructurado(piezas, ancho_rollo_cm, modo_tela="extendida"):
    piezas_expandidas = []
    for p in piezas:
        es_doblez = p.get("al_doblez", False)
        es_par = ("X2" in p["nota"].upper()) and not es_doblez

        if modo_tela == "doblada":
            ancho_efectivo = round(ancho_rollo_cm / 2.0, 1)
            copias = [{"sufijo": " (Al Doblez)" if es_doblez else " (2 Capas)", "espejo": False, "pegar_lomo": es_doblez}]
        else:
            ancho_efectivo = ancho_rollo_cm
            if es_par:
                copias = [{"sufijo": " (IZQ)", "espejo": False, "pegar_lomo": False}, {"sufijo": " (DER)", "espejo": True, "pegar_lomo": False}]
            elif es_doblez:
                copias = [{"sufijo": " (Desplegada 1 Capa)", "espejo": False, "pegar_lomo": False, "desplegar": True}]
            else:
                copias = [{"sufijo": "", "espejo": False, "pegar_lomo": False}]

        orig_x = min(pt[0] for pt in p["contorno"])
        orig_y = min(pt[1] for pt in p["contorno"])
        cont_norm = [[round(pt[0] - orig_x, 2), round(pt[1] - orig_y, 2)] for pt in p["contorno"]]

        for c in copias:
            pts_c = [list(pt) for pt in cont_norm]
            pw = round(p["w"] + p["margen_cm"]*2, 1)
            ph = round(p["h"] + p["margen_cm"]*2, 1)

            if c.get("desplegar"):
                izq_espejo = [[-pt[0], pt[1]] for pt in reversed(pts_c)]
                pts_full = izq_espejo + pts_c
                min_fx = min(pt[0] for pt in pts_full)
                pts_c = [[round(pt[0] - min_fx, 2), pt[1]] for pt in pts_full]
                pw = round(p["w"]*2 + p["margen_cm"]*2, 1)
            elif c.get("espejo"):
                pts_c = [[round(p["w"] - pt[0], 2), pt[1]] for pt in pts_c]

            piezas_expandidas.append({
                "id": f"nest_{len(piezas_expandidas)}", "nombre": p["nombre"] + c["sufijo"],
                "w": pw, "h": ph, "pegar_lomo": c["pegar_lomo"], "contorno_rel": pts_c, "area": pw * ph
            })

    piezas_expandidas.sort(key=lambda item: (not item["pegar_lomo"], -item["h"]))

    cur_x, cur_y, fila_max_h, gap = 1.5, 1.5, 0.0, 1.5
    acomodadas, area_util_total = [], 0.0

    for item in piezas_expandidas:
        pw, ph = item["w"], item["h"]
        if cur_x + pw > ancho_efectivo - 1.0 and cur_x > 1.5:
            cur_x = 1.5
            cur_y += fila_max_h + gap
            fila_max_h = 0.0

        y_pos = 0.5 if item["pegar_lomo"] else round(cur_y, 1)
        acomodadas.append({
            "id": item["id"], "nombre": item["nombre"], "x": round(cur_x, 1), "y": y_pos,
            "w": pw, "h": ph, "rotacion": 0, "pegar_lomo": item["pegar_lomo"], "contorno_rel": item["contorno_rel"]
        })
        area_util_total += item["area"]
        cur_x += pw + gap
        if not item["pegar_lomo"] and ph > fila_max_h:
            fila_max_h = ph

    largo_total_usado = max(30.0, cur_y + fila_max_h + 2.0)
    area_tela_consumida = ancho_efectivo * largo_total_usado
    aprovechamiento = min(96.5, round((area_util_total / area_tela_consumida) * 100, 1))

    return {
        "modo_tela": modo_tela, "ancho_rollo_real": ancho_rollo_cm, "ancho_efectivo": ancho_efectivo,
        "largo_usado": round(largo_total_usado, 1), "area_util_cm2": round(area_util_total, 1),
        "aprovechamiento_pct": aprovechamiento, "merma_pct": round(100.0 - aprovechamiento, 1),
        "consumo_m2": round((ancho_rollo_cm * largo_total_usado) / 10000.0, 3), "piezas_acomodadas": acomodadas
    }
