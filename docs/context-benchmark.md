# Cuánto texto necesita recibir el asistente

Para dos preguntas de lectura comparamos tres formas de consultar el mismo PDF. Medimos el texto completo, el texto de las páginas de referencia y la respuesta de una búsqueda local de pasajes. Esta última incluye las claves JSON, el nombre del archivo, su huella, los números de página y los fragmentos. Los tokens corresponden a la codificación `o200k_base` de `tiktoken 0.12.0`. Los bytes corresponden a UTF-8. Las mediciones excluyen instrucciones, respuestas del modelo, imágenes, llamadas posteriores y costos de ejecución.

| Pregunta | PDF completo, bytes / tokens | Páginas de referencia, bytes / tokens | JSON de la búsqueda, bytes / tokens | Páginas devueltas, en orden |
|---|---:|---:|---:|---|
| ¿Cómo puede disminuir el error cuando se suaviza un pico? | 222 135 / 54 643 | 2 299 / 477 | 1 328 / 318 | 23, 25 |
| ¿Cómo cambia la clorofila *a* al agregar hierro y cómo se compara el resultado entre sitios? | 150 551 / 44 308 | 9 225 / 2 652 | 1 869 / 553 | 17, 12, 11 |

## Qué evidencia se recuperó

- **Pronóstico.** Las expresiones `double-penalty` y `mean absolute error` recuperaron la página 25, donde la figura 4 ilustra el error de posición y su efecto sobre el indicador. La página 23 apareció primero. La referencia para esta pregunta era la página 25 (1 de 1 recuperada). Para explicar el dibujo hay que abrir ambos paneles y contrastarlos con el pie.
- **Clorofila.** Las expresiones `Chl a`, `Fe addition` y `Weddell Sea` recuperaron una de tres páginas de referencia. La página 11 contiene el resultado de la adición de hierro. Faltaron la página 10, que describe las condiciones iniciales y remite a la figura, y la página 14, que contiene los paneles 5e–h. La página 12 muestra otra variable, la eficiencia fotosintética. Para responder se debe seguir la referencia a la figura 5, revisar las escalas de sus paneles y la replicación por tratamiento. Si se recibe solo el primer JSON, la comparación queda incompleta.

Las páginas de referencia se eligieron para estas preguntas concretas. La columna central muestra cuánto texto recibiría un lector que ya supiera dónde buscar. Una página recuperada cuenta como acierto aunque el fragmento omita parte de la evidencia. Solo se probaron dos consultas en inglés sobre PDF con capa de texto. El porcentaje de páginas recuperadas y el tamaño de los fragmentos no miden comprensión ni permiten estimar el ahorro total de una conversación. Para ver qué comprobaron los lectores simulados, consulta las [pruebas de lectura](reading-trials.md).

## Reproducir

Desde la raíz del repositorio, con Python 3, Poppler (`pdfinfo` y `pdftotext`) y acceso a los PDF, ejecuta lo siguiente. Los resultados de la tabla se obtuvieron con Python 3.12.16 y Poppler 25.03.0. Conserva los nombres de archivo para reproducir el tamaño del JSON. Para medir únicamente bytes, omite la instalación de `tiktoken` y la opción `--tokens`. La primera carga de la codificación puede requerir acceso a internet.

```sh
mkdir -p /tmp/marine-benchmark
curl -fL 'https://egusphere.copernicus.org/preprints/2026/egusphere-2026-7469/egusphere-2026-7469.pdf' -o /tmp/marine-benchmark/Best_practices_in_deep_learning_for_oceanography.pdf
curl -fL 'https://bg.copernicus.org/articles/21/4637/2024/bg-21-4637-2024.pdf' -o /tmp/marine-benchmark/eich.pdf
python3 -m venv /tmp/marine-benchmark/venv
/tmp/marine-benchmark/venv/bin/python -m pip install 'tiktoken==0.12.0'
/tmp/marine-benchmark/venv/bin/python evaluation/benchmark.py \
  --forecast /tmp/marine-benchmark/Best_practices_in_deep_learning_for_oceanography.pdf \
  --iron /tmp/marine-benchmark/eich.pdf --tokens
```

El programa usa `pdftotext -enc UTF-8 -eol unix` para extraer el documento completo y cada página de referencia. Las páginas comienzan en 1 y siguen el orden físico del PDF. Ejecuta `passages.py` con `--limit 3 --chars 480` y un argumento `--term` por expresión. Cuenta toda la salida estándar, incluido el salto de línea final. La comparación verifica la huella SHA-256 del PDF antes de medir.

| Edición | SHA-256 |
|---|---|
| Alvera-Azcárate et al. (2026), preprint, *Best practices in deep learning for oceanography*. [DOI](https://doi.org/10.5194/egusphere-2026-7469) | `108d61b65e511ab3229089aca0a3223cfc0ec979edbf191b003a9bb97047645c` |
| Eich et al. (2024), *Temperature-enhanced effects of iron on Southern Ocean phytoplankton*. [DOI](https://doi.org/10.5194/bg-21-4637-2024) | `8e26ad852c2ea922f9bd0f836174f1d4a44cb1658afd139e8c23d5c3e86a7b4c` |
