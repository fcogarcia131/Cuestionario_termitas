# Cuestionario sobre termitas

Páginas:
- `index.html`: menú principal con los tres cuestionarios y la clasificación de cada uno.
- `teorico.html`: cuestionario teórico (6 bloques).
- `identificacion.html`: cuestionario con fotos sobre identificación y comportamiento de las termitas (30 preguntas de un banco de 270, todas con fotos del libro de David Mora, en 4 bloques: soldados, castas, alados e indicios, daños, nidos y comportamiento).
- `identificacion_generos.html`: la misma colección de 270 preguntas con fotos, pero con un bloque por cada género del libro (Coptotermes, Heterotermes, Reticulitermes, Cryptotermes, Nasutitermes, Kalotermes, Bifiditermes, Neotermes y Termes); 30 preguntas por cuestionario. `identificacion_especies.html` redirige aquí.

Cuestionario tipo test en una sola página HTML. Cada vez que se abre o se pulsa «Nuevo cuestionario» genera 30 preguntas al azar (6 bloques) a partir de un banco de 156, sin límite de tiempo. El bloque 5 tiene preguntas con fotos para identificar soldados, obreras, alados y pellets. El bloque 6 trata la diferenciación entre termitas y larvas xilófagas (carcomas).

- Al responder, marca en verde la correcta y muestra la explicación y la fuente (documento, apartado y página).
- Al finalizar, da la nota de 0 a 10, la calificación, el resultado por bloques y la lista de preguntas falladas o en blanco con la respuesta correcta y la fuente.
- Se puede imprimir o guardar en PDF.

**Fuentes:** PNE 56418 *Protocolo de actuación en cascos urbanos afectados por ataques de termitas subterráneas* (borrador; versión publicada UNE 56418:2016), la guía *Termitas. Tratamiento y métodos de control*, el libro *660 fotografías sobre las termitas y su control* de D. Mora (solo datos en texto, citados), la ficha de Texas A&M sobre *Reticulitermes* y los artículos de Lainé y Wright (2003), Cárdenas et al. (2018), Oberst et al. (2018), Chouvenc (2025), Chouvenc et al. (2016), Chouvenc, Helmick y Su (2015), Hernández-Teixidor et al. (2024) y Khan et al. (2024).

**Fotos:** las de la carpeta `img/` (y `img/id/`) son © David Mora, del libro *660 fotografías sobre las termitas y su control*, y se publican con su permiso. Los PDF no se incluyen por derechos de autor. Algunos datos reflejan la fecha de cada documento y pueden haber cambiado.

**Añadir preguntas:** edita el array `BANK` de `index.html`. Para una pregunta con foto, añade `img` (ruta en `img/`) y `credit`.

**Registrar resultados (opcional):** rellena `FORM_URL` y `FORM_FIELDS` en `index.html` con un formulario de Google.
