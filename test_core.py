# -*- coding: utf-8 -*-
import unittest
from core.catalogs import TALLAS_CATALOGO
from core.geometry_engine import calcular_indumentaria_completa, calcular_escalado_industrial, calcular_nesting_estructurado
from modules.ai_pattern_studio import analizar_referencia_visual

class TestVektorTexV13(unittest.TestCase):
    def test_calce_torso_manga_cuello(self):
        m = TALLAS_CATALOGO["dama"]["M"]
        t = {"tipo_manga": "montada", "tipo_cuello": "camisero", "tipo_puno": "sencillo"}
        res = calcular_indumentaria_completa(m, t, "dama", "corpino")
        self.assertGreaterEqual(len(res["piezas"]), 5)
        for c in res["calce"]:
            self.assertEqual(c["estado"], "CALCE EXACTO")

    def test_escalado_industrial(self):
        m = TALLAS_CATALOGO["caballero"]["M"]
        res = calcular_indumentaria_completa(m, {}, "caballero", "pantalon")
        esc = calcular_escalado_industrial(res["piezas"], ["XS", "S", "M", "L", "XL"])
        self.assertEqual(len(esc["tabla"]), len(res["piezas"]))

    def test_ai_studio(self):
        out = analizar_referencia_visual({"descripcion_usuario": "camisa manga larga con cuello camisero", "medida_referencia_cm": 92})
        self.assertEqual(out["subtipo_sugerido"], "corpino")

if __name__ == "__main__":
    unittest.main()
