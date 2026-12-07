# Localizar pasajes para una pregunta de lectura

Una estudiante de ecología pregunta si una corriente podría transportar larvas. En un artículo de circulación, primero identifica qué términos emplea el texto para la variable o el método. Si aparecen *particle tracking* y *velocity field*, busca esas expresiones en el idioma de la publicación. El resultado permite abrir las páginas candidatas y decidir si el artículo estudió larvas, partículas idealizadas o únicamente velocidades del agua.

Desde la carpeta del skill, con Python 3.9+ y Poppler instalado:

```bash
python3 scripts/passages.py "./articulo.pdf" --term "particle tracking" --term "velocity field" --limit 2 --chars 360
```

Para leer el contexto de un resultado en la página física 6:

```bash
python3 scripts/pdf.py text "./articulo.pdf" --pages 6 --max-chars 3200
```

## Opciones y alcance

| Opción | Uso |
| --- | --- |
| `--term` | Entre 1 y 8 términos o frases. Cada uno admite hasta 80 caracteres y debe caber en la mitad de un fragmento. Las mayúsculas y los espacios repetidos se normalizan para buscar. Los acentos se conservan. Incluye las variantes terminológicas que te interesen. |
| `--limit` | Devuelve como máximo un fragmento por página y entre 1 y 10 fragmentos en total. El valor predeterminado es 3. |
| `--chars` | Longitud máxima por fragmento, entre 120 y 1200 caracteres. El valor predeterminado es 480. |
| `--pages` | Restringe la búsqueda a páginas físicas, por ejemplo `2,5-8`, hasta 20 por llamada. Si omites esta opción, procesa el documento completo hasta 200 páginas. Para documentos más extensos selecciona páginas. El archivo puede tener hasta 512 MiB. |

El buscador divide el texto en fragmentos que se superponen. Prioriza las ventanas que contienen más términos diferentes, después las que acumulan más apariciones (hasta tres por término). Si hay empate conserva el primer fragmento de cada página y ordena las páginas por su número físico. Los encabezados y las referencias bibliográficas también pueden coincidir. Una palabra con guion al final del renglón, una sigla o un sinónimo pueden pasar inadvertidos. Las imágenes y sus datos gráficos requieren inspección visual.

## Cómo actuar según el resultado

| Estado JSON | Siguiente paso |
| --- | --- |
| `matches` | Lee `pdf_page` y `terms` de cada fragmento. Abre la sección y comprueba quién formula la afirmación, a qué datos se refiere y dónde aparecen las unidades o los supuestos. Para una figura o tabla, sigue el procedimiento de [inspección visual](pdf.md). |
| `no_match` | Hubo texto extraíble. Verifica los términos, abre el índice o los encabezados y revisa otras páginas si limitaste la búsqueda. Mantén la pregunta abierta. |
| `no_text` | Ninguna de las páginas consultadas entregó texto. Abre el PDF en el visor para leer esas páginas o usa una copia con OCR y verifica el resultado visualmente. |

`matching_pages` cuenta todas las páginas con coincidencias antes de aplicar el límite de salida. `pages_without_text` permite detectar una cobertura parcial incluso cuando hay resultados. Conserva el `sha256` con la pregunta, los términos y las páginas revisadas si la sesión continúa más adelante. Para ahorrar contexto, lleva al chat los fragmentos pertinentes y recupera la evidencia completa cuando una afirmación dependa de ella. El tamaño en caracteres solo aproxima el volumen de texto que recibe el agente. La selección de palabras y de páginas define qué puede encontrar la búsqueda.
