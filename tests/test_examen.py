import json
import random
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
import examen_termitas as ex  # noqa: E402


class TestBanco(unittest.TestCase):
    def setUp(self):
        self.banco = ex.cargar_banco(RAIZ / "preguntas_termitas.json")

    def test_banco_valido(self):
        self.assertEqual(ex.validar_banco(self.banco), [])

    def test_todas_tienen_fuente_con_pagina(self):
        for p in self.banco["preguntas"]:
            self.assertTrue(p["fuente"].get("apartado"), p["id"])
            self.assertTrue(p["fuente"].get("pagina"), p["id"])


class TestCorreccion(unittest.TestCase):
    def setUp(self):
        banco = ex.cargar_banco(RAIZ / "preguntas_termitas.json")
        self.examen = ex.generar_examen(banco["preguntas"], 10, random.Random(1))

    def test_todo_bien(self):
        for e in self.examen:
            e["respuesta"] = e["correcta"]
        self.assertEqual(ex.corregir(self.examen, False)["nota"], 10)

    def test_mitad_y_blancos(self):
        for i, e in enumerate(self.examen):
            e["respuesta"] = e["correcta"] if i < 5 else None
        r = ex.corregir(self.examen, True)
        self.assertEqual((r["nota"], r["blancos"], r["fallos"]), (5, 5, 0))

    def test_penalizacion(self):
        for i, e in enumerate(self.examen):
            e["respuesta"] = e["correcta"] if i < 6 else (e["correcta"] + 1) % len(e["opciones"])
        self.assertEqual(ex.corregir(self.examen, False)["nota"], 6)
        self.assertAlmostEqual(ex.corregir(self.examen, True)["nota"], round(10 * (6 - 4 / 3) / 10, 2))

    def test_semilla_reproducible(self):
        banco = ex.cargar_banco(RAIZ / "preguntas_termitas.json")
        a = ex.generar_examen(banco["preguntas"], 10, random.Random(42))
        b = ex.generar_examen(banco["preguntas"], 10, random.Random(42))
        self.assertEqual([(e["p"]["id"], e["opciones"]) for e in a], [(e["p"]["id"], e["opciones"]) for e in b])


if __name__ == "__main__":
    unittest.main()
