#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Examen tipo test sobre termitas.

Genera un examen aleatorio a partir del banco de preguntas (preguntas_termitas.json),
lo corrige, muestra la nota y, para cada pregunta fallada o en blanco, indica la
respuesta correcta, una breve explicación y la fuente (documento, apartado y página).

Solo usa la biblioteca estándar de Python 3.8 o posterior.

Uso rápido:
    python examen_termitas.py                 # 20 preguntas al azar
    python examen_termitas.py -n 30           # 30 preguntas
    python examen_termitas.py --fuente guia   # solo preguntas de la guía
    python examen_termitas.py --penalizar     # cada fallo resta 1/(opciones-1)
    python examen_termitas.py --guardar       # guarda un informe .md con el resultado
    python examen_termitas.py --solucionario  # imprime todas las preguntas con su respuesta
"""

import argparse
import datetime as dt
import json
import os
import random
import sys
from pathlib import Path

BANCO_POR_DEFECTO = Path(__file__).with_name("preguntas_termitas.json")
LETRAS = "ABCDEFGH"
ALIAS_FUENTE = {"pne": "PNE56418", "norma": "PNE56418", "une": "PNE56418", "guia": "GUIA", "guía": "GUIA"}


# ----------------------------------------------------------------- colores
class Color:
    activo = True

    @classmethod
    def _c(cls, codigo, texto):
        return f"\033[{codigo}m{texto}\033[0m" if cls.activo else texto

    @classmethod
    def verde(cls, t): return cls._c("32", t)

    @classmethod
    def rojo(cls, t): return cls._c("31", t)

    @classmethod
    def amarillo(cls, t): return cls._c("33", t)

    @classmethod
    def negrita(cls, t): return cls._c("1", t)

    @classmethod
    def gris(cls, t): return cls._c("90", t)


def preparar_colores(desactivar):
    if desactivar or not sys.stdout.isatty() or os.environ.get("NO_COLOR"):
        Color.activo = False
    elif os.name == "nt":
        os.system("")  # activa las secuencias ANSI en la consola de Windows


# ----------------------------------------------------------------- banco
def cargar_banco(ruta):
    with open(ruta, encoding="utf-8") as f:
        datos = json.load(f)
    errores = validar_banco(datos)
    if errores:
        raise ValueError("El banco de preguntas tiene errores:\n  - " + "\n  - ".join(errores))
    return datos


def validar_banco(datos):
    errores = []
    docs = datos.get("documentos", {})
    ids = set()
    for i, p in enumerate(datos.get("preguntas", []), 1):
        ref = p.get("id", f"#{i}")
        for campo in ("id", "pregunta", "respuesta_correcta", "distractores", "fuente"):
            if campo not in p:
                errores.append(f"{ref}: falta el campo '{campo}'")
        if ref in ids:
            errores.append(f"{ref}: id repetido")
        ids.add(ref)
        distractores = p.get("distractores", [])
        if not 1 <= len(distractores) <= len(LETRAS) - 1:
            errores.append(f"{ref}: debe tener entre 1 y {len(LETRAS) - 1} distractores")
        if p.get("respuesta_correcta") in distractores:
            errores.append(f"{ref}: la respuesta correcta aparece también como distractor")
        if len(set(distractores)) != len(distractores):
            errores.append(f"{ref}: distractores repetidos")
        doc = p.get("fuente", {}).get("documento")
        if doc not in docs:
            errores.append(f"{ref}: documento de fuente desconocido '{doc}'")
    if not datos.get("preguntas"):
        errores.append("no hay preguntas")
    return errores


def texto_fuente(pregunta, documentos):
    f = pregunta["fuente"]
    doc = documentos[f["documento"]]
    partes = [doc["titulo"]]
    if f.get("apartado"):
        partes.append(f"apdo. {f['apartado']}")
    if f.get("pagina"):
        partes.append(f"p. {f['pagina']}")
    return ", ".join(partes) + f" [{doc['archivo']}]"


# ----------------------------------------------------------------- examen
def generar_examen(preguntas, n, rng):
    seleccion = rng.sample(preguntas, min(n, len(preguntas)))
    examen = []
    for p in seleccion:
        opciones = [p["respuesta_correcta"]] + list(p["distractores"])
        rng.shuffle(opciones)
        examen.append({"p": p, "opciones": opciones, "correcta": opciones.index(p["respuesta_correcta"])})
    return examen


def pedir_respuesta(num_opciones):
    validas = LETRAS[:num_opciones]
    while True:
        try:
            r = input(f"Tu respuesta ({'/'.join(validas)}, Intro = en blanco, S = salir): ").strip().upper()
        except EOFError:
            return "SALIR"
        if r == "":
            return None
        if r == "S":
            return "SALIR"
        if len(r) == 1 and r in validas:
            return validas.index(r)
        print(Color.amarillo("  Respuesta no válida, prueba otra vez."))


def corregir(examen, penalizar):
    aciertos = sum(1 for e in examen if e["respuesta"] == e["correcta"])
    blancos = sum(1 for e in examen if e["respuesta"] is None)
    fallos = len(examen) - aciertos - blancos
    puntos = float(aciertos)
    if penalizar:
        for e in examen:
            if e["respuesta"] is not None and e["respuesta"] != e["correcta"]:
                puntos -= 1 / (len(e["opciones"]) - 1)
    puntos = max(puntos, 0.0)
    nota = round(10 * puntos / len(examen), 2) if examen else 0.0
    return {"aciertos": aciertos, "fallos": fallos, "blancos": blancos, "nota": nota, "total": len(examen)}


def calificacion(nota):
    if nota < 5:
        return "Suspenso"
    if nota < 7:
        return "Aprobado"
    if nota < 9:
        return "Notable"
    return "Sobresaliente"


def mostrar_resultado(examen, res, documentos, penalizar):
    print("\n" + "=" * 70)
    print(Color.negrita("RESULTADO"))
    print("=" * 70)
    color = Color.verde if res["nota"] >= 5 else Color.rojo
    nota_txt = f"{res['nota']:.2f} / 10"
    print(f"Nota: {color(Color.negrita(nota_txt))}  ({calificacion(res['nota'])})")
    print(f"Aciertos: {res['aciertos']}   Fallos: {res['fallos']}   En blanco: {res['blancos']}   Total: {res['total']}")
    if penalizar:
        print(Color.gris("Cada fallo resta 1/(número de opciones - 1). Las preguntas en blanco no restan."))

    revisar = [(i, e) for i, e in enumerate(examen, 1) if e["respuesta"] != e["correcta"]]
    if not revisar:
        print(Color.verde("\n¡Todo correcto! No hay preguntas que revisar."))
        return
    print("\n" + Color.negrita("PREGUNTAS FALLADAS O EN BLANCO"))
    print("-" * 70)
    for i, e in revisar:
        p = e["p"]
        estado = Color.amarillo("EN BLANCO") if e["respuesta"] is None else Color.rojo("FALLADA")
        print(f"\n{i}. [{estado}] {p['pregunta']}")
        if e["respuesta"] is not None:
            print(Color.rojo(f"   ✗ Tu respuesta: {LETRAS[e['respuesta']]}) {e['opciones'][e['respuesta']]}"))
        print(Color.verde(f"   ✓ Correcta:     {LETRAS[e['correcta']]}) {e['opciones'][e['correcta']]}"))
        if p.get("explicacion"):
            print(f"   Explicación: {p['explicacion']}")
        print(Color.gris(f"   Fuente: {texto_fuente(p, documentos)}"))


def informe_markdown(examen, res, documentos, penalizar, semilla):
    ahora = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    lineas = [
        "# Resultado del examen de termitas", "",
        f"- Fecha: {ahora}",
        f"- Semilla: {semilla} (repite el mismo examen con `--semilla {semilla}`)",
        f"- **Nota: {res['nota']:.2f} / 10 ({calificacion(res['nota'])})**",
        f"- Aciertos: {res['aciertos']} · Fallos: {res['fallos']} · En blanco: {res['blancos']} · Total: {res['total']}",
        f"- Penalización por fallo: {'sí' if penalizar else 'no'}", "",
        "## Detalle", "",
    ]
    for i, e in enumerate(examen, 1):
        p = e["p"]
        if e["respuesta"] == e["correcta"]:
            marca = "✅ Correcta"
        elif e["respuesta"] is None:
            marca = "⬜ En blanco"
        else:
            marca = "❌ Fallada"
        lineas.append(f"### {i}. {p['pregunta']}")
        lineas.append(f"*{marca}*")
        lineas.append("")
        for j, op in enumerate(e["opciones"]):
            extra = ""
            if j == e["correcta"]:
                extra = " ← **correcta**"
            elif j == e["respuesta"]:
                extra = " ← tu respuesta"
            lineas.append(f"- {LETRAS[j]}) {op}{extra}")
        lineas.append("")
        if e["respuesta"] != e["correcta"] and p.get("explicacion"):
            lineas.append(f"**Explicación:** {p['explicacion']}")
            lineas.append("")
        lineas.append(f"**Fuente:** {texto_fuente(p, documentos)}")
        lineas.append("")
    return "\n".join(lineas)


def imprimir_solucionario(preguntas, documentos):
    for p in preguntas:
        print(f"\n[{p['id']}] {p['pregunta']}")
        print(Color.verde(f"   ✓ {p['respuesta_correcta']}"))
        for d in p["distractores"]:
            print(Color.gris(f"   ✗ {d}"))
        print(Color.gris(f"   Fuente: {texto_fuente(p, documentos)}"))
    print(f"\nTotal: {len(preguntas)} preguntas.")


# ----------------------------------------------------------------- main
def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="Examen tipo test sobre termitas con corrección y fuentes.")
    ap.add_argument("-n", "--num", type=int, default=20, help="número de preguntas (por defecto 20)")
    ap.add_argument("--fuente", choices=sorted(ALIAS_FUENTE), help="limitar a una fuente: pne/norma/une o guia")
    ap.add_argument("--semilla", type=int, help="semilla para repetir exactamente el mismo examen")
    ap.add_argument("--penalizar", action="store_true", help="cada fallo resta 1/(opciones-1) acierto")
    ap.add_argument("--guardar", nargs="?", const="", metavar="ARCHIVO",
                    help="guardar el resultado en Markdown (por defecto resultado_AAAAMMDD_HHMM.md)")
    ap.add_argument("--banco", default=str(BANCO_POR_DEFECTO), help="ruta al JSON del banco de preguntas")
    ap.add_argument("--solucionario", action="store_true", help="mostrar todas las preguntas con su respuesta y salir")
    ap.add_argument("--validar", action="store_true", help="solo comprobar que el banco de preguntas es correcto")
    ap.add_argument("--sin-color", action="store_true", help="desactivar colores")
    return ap.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    preparar_colores(args.sin_color)
    try:
        banco = cargar_banco(args.banco)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(Color.rojo(f"No se pudo cargar el banco de preguntas: {exc}"))
        return 2
    documentos = banco["documentos"]
    preguntas = banco["preguntas"]
    if args.fuente:
        preguntas = [p for p in preguntas if p["fuente"]["documento"] == ALIAS_FUENTE[args.fuente]]

    if args.validar:
        print(Color.verde(f"Banco correcto: {len(banco['preguntas'])} preguntas."))
        return 0
    if args.solucionario:
        imprimir_solucionario(preguntas, documentos)
        return 0
    if args.num < 1:
        print(Color.rojo("El número de preguntas debe ser al menos 1."))
        return 2

    semilla = args.semilla if args.semilla is not None else random.SystemRandom().randrange(1, 10**6)
    rng = random.Random(semilla)
    examen = generar_examen(preguntas, args.num, rng)

    print(Color.negrita(f"\nEXAMEN TIPO TEST: TERMITAS ({len(examen)} preguntas)"))
    print(Color.gris(f"Semilla {semilla}. Fuentes: " + "; ".join(d["titulo"] for d in documentos.values())))
    if args.num > len(examen):
        print(Color.amarillo(f"Solo hay {len(examen)} preguntas disponibles con ese filtro."))

    for i, e in enumerate(examen, 1):
        print(f"\n{Color.negrita(f'{i}/{len(examen)}.')} {e['p']['pregunta']}")
        for j, op in enumerate(e["opciones"]):
            print(f"   {LETRAS[j]}) {op}")
        r = pedir_respuesta(len(e["opciones"]))
        if r == "SALIR":
            print(Color.amarillo("\nExamen interrumpido. Las preguntas restantes cuentan como en blanco."))
            for resto in examen[i - 1:]:
                resto.setdefault("respuesta", None)
            break
        e["respuesta"] = r

    res = corregir(examen, args.penalizar)
    mostrar_resultado(examen, res, documentos, args.penalizar)

    if args.guardar is not None:
        nombre = args.guardar or f"resultado_{dt.datetime.now():%Y%m%d_%H%M}.md"
        Path(nombre).write_text(informe_markdown(examen, res, documentos, args.penalizar, semilla), encoding="utf-8")
        print(Color.gris(f"\nInforme guardado en {nombre}"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
