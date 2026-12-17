# Examen tipo test de termitas

Script en Python que genera un examen tipo test aleatorio sobre termitas, lo corrige, muestra la nota y, en cada pregunta fallada o en blanco, marca tu respuesta, la respuesta correcta, una breve explicación y la fuente (documento, apartado y página).

## Fuentes del banco de preguntas (77 preguntas)

| Clave | Documento | Preguntas |
|---|---|---|
| `PNE56418` | PNE 56418. *Protocolo de actuación en cascos urbanos afectados por ataques de termitas subterráneas* (borrador; versión publicada: UNE 56418:2016) | 60 |
| `GUIA` | *Termitas. Tratamiento y métodos de control* (guía divulgativa) | 17 |

Las fuentes sobre recuento y estimación de colonias (Lincoln, captura-recaptura, tablas de capturas) se han dejado fuera a propósito.

> Los PDF de las fuentes **no** se incluyen en el repositorio porque tienen derechos de autor. Las preguntas citan el documento, el apartado y la página para consultarlos.
> Algunos datos (registro de productos, normativa, especies citadas en España) reflejan la fecha de cada fuente y pueden haber cambiado.

## Requisitos

Python 3.8 o posterior. No necesita instalar nada.

## Uso

```bash
python examen_termitas.py                 # 20 preguntas al azar
python examen_termitas.py -n 40           # 40 preguntas
python examen_termitas.py --fuente pne    # solo la norma (pne/norma/une) o --fuente guia
python examen_termitas.py --penalizar     # cada fallo resta 1/3 de acierto (4 opciones)
python examen_termitas.py --semilla 1234  # repetir exactamente el mismo examen
python examen_termitas.py --guardar       # guardar el resultado en resultado_AAAAMMDD_HHMM.md
python examen_termitas.py --solucionario  # ver todas las preguntas con su respuesta
python examen_termitas.py --validar       # comprobar el banco de preguntas
```

Durante el examen responde con la letra (A, B, C o D). Pulsa Intro para dejar una pregunta en blanco o `S` para terminar antes (las restantes cuentan en blanco).

**Nota:** sobre 10 = aciertos / total × 10 (con `--penalizar`, cada fallo resta 1/(opciones − 1); las preguntas en blanco no restan y la nota mínima es 0). Calificación: Suspenso < 5, Aprobado < 7, Notable < 9, Sobresaliente ≥ 9.

## Añadir preguntas

Edita `preguntas_termitas.json`. Cada pregunta tiene este formato (el script baraja las opciones):

```json
{
  "id": "N61",
  "pregunta": "Texto de la pregunta",
  "respuesta_correcta": "La opción correcta",
  "distractores": ["Opción falsa 1", "Opción falsa 2", "Opción falsa 3"],
  "explicacion": "Por qué es correcta (se muestra si fallas)",
  "fuente": {"documento": "PNE56418", "apartado": "4.4", "pagina": 9}
}
```

Para una fuente nueva, añádela en `documentos` con su `titulo` y `archivo`. Después ejecuta `python examen_termitas.py --validar`.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

GitHub Actions las ejecuta en cada push (`.github/workflows/tests.yml`).
