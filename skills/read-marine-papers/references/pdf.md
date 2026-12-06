# PDF, figuras y trabajo por lotes

## Elegir el insumo mínimo

Una página web, un preprint y la versión editorial pueden tener datos, figuras y paginaciones diferentes. Registra cuál leíste, su DOI o URL cuando esté comprobado y qué secciones o suplementos pudiste abrir. **PDF p. 1** es la primera página física del archivo. Si el artículo imprime otro número, añade ambos. Ancla el panel, sección, tabla o ecuación por su identificador real.

Usa el visor o lector nativo si puede localizar páginas y mostrar figuras. Como alternativa, desde la carpeta del skill, estos comandos usan Python 3.9+ y, salvo el inventario, Poppler local en el PATH. En Windows puedes usar `py -3` en el lugar de `python3`. Las salidas normales son JSON. El único comando que crea un archivo por sí mismo es `render`.

```bash
python3 scripts/pdf.py inventory "./articulos" > inventario.json
python3 scripts/pdf.py info "./articulos/paper.pdf"
python3 scripts/pdf.py text "./articulos/paper.pdf" --pages 1,3-4 --max-chars 3000
python3 scripts/pdf.py candidates "./articulos/paper.pdf" --pages 3-9
python3 scripts/pdf.py render "./articulos/paper.pdf" --page 6 --size 1800 --out "./p06.png"
python3 scripts/pdf.py render "./articulos/paper.pdf" --page 6 --size 1800 --crop 110 210 550 420 --out "./p06-panel-b.png"
```

| Comando | Cuándo conviene | Qué devuelve |
| --- | --- | --- |
| `inventory` | Preparar fichas individuales de una carpeta | Rutas relativas ordenadas, `note_id` seguro por ruta, SHA-256, tamaño y duplicados byte a byte. Por defecto hasta 1000 PDFs y 512 MiB por archivo. Omite enlaces simbólicos internos. |
| `info` | Determinar el rango de lectura | Cuenta de páginas, indicador de cifrado y versión PDF, cuando están disponibles. |
| `text` | Leer título, resumen, un método o una discusión con su página | Texto por página física y avisos. `has_more` informa si queda texto a partir de `offset` + `max_chars`. Usa `--offset` para continuar en la misma página si truncaste el texto. |
| `candidates` | Localizar páginas con leyendas sin volcar el texto al chat | Hasta 80 indicios en líneas que comienzan como leyendas de figuras o tablas. Confirma cada localización. Un resultado vacío también es posible con leyendas en otra columna, sin numeración o no extraíbles. |
| `render` | Inspeccionar una figura, ecuación o tabla cuyo diseño importa | PNG de una página o un recorte. El directorio de salida debe existir y el nombre debe ser nuevo. El recorte usa píxeles `X Y W H` desde la esquina superior izquierda de la vista completa obtenida con el mismo `--size`. |

El inventario identifica por contenido las copias byte a byte. Conserva las rutas alternativas en el índice y evita releer la misma copia. Trata como versiones distintas los archivos con diferentes hashes, incluso si parecen tener el mismo título. Un cambio de contenido con la misma ruta conserva el `note_id` y requiere invalidar las lecturas anteriores. Si se mueve el archivo, confronta DOI, versión y hash para conservar la ficha adecuada. Los registros `too_large`, `unreadable` y `changed_during_read` requieren revisión y no tienen hash confiable.

Para ahorrar contexto, guarda el inventario local y recorre subconjuntos según el objetivo. Usa portada, encabezados, final y las páginas pertinentes para la primera pasada. Lee evidencias extensas de pocos artículos y paneles seleccionados en la segunda. Si reutilizas salidas, asócialas al hash, versión del programa, página, opciones y coordenadas. Los comandos `text` y `candidates` procesan hasta 20 páginas por llamada, que pueden ser discontinuas. Ajusta `--timeout` si un archivo razonable necesita más que los 45 segundos predeterminados.

## De una leyenda a evidencia visual

1. Elige una sola pregunta o afirmación que necesite explicación o examen. Busca en resultados y métodos dónde se cita la figura. Usa la leyenda, referencias cruzadas o `candidates` para marcar un máximo inicial de dos o tres paneles decisivos. Prioriza una comparación, un control o una imagen de validación que pueda cambiar la interpretación.
2. Abre la página completa para ubicar la figura, título, leyenda, paneles y escala común. En modo guiado indícale primero a la persona qué página/panel mirar y espera a que lo revise antes de explicarlo. En modo directo inspecciona la página si tu herramienta permite visión.
3. Amplía o recorta preservando la leyenda, los ejes, la barra de color y cualquier panel con el que se compare. Relaciona los paneles con los métodos y las condiciones del muestreo, experimento o modelo. Revisa variable, unidad, orientación, escala, transformación, intervalo, punto de referencia, qué incertidumbre se muestra y cuántas observaciones la sustentan si se declara. En mapas comprueba región, proyección o coordenadas cuando importen. En imágenes comprueba escala espacial y tratamientos.
4. Registra por separado **lo que ves**, **cómo lo interpretan los autores** y **qué inferencia propones tú**. Si la figura solo muestra una estimación modelada, ubica la validación con observaciones, cuando exista. Cada afirmación debe apuntar a PDF p. N, figura y panel, incluyendo la tabla o sección metodológica si aporta contexto crítico.
5. Registra el estado visual de cada panel como `inspeccionado`, `solo-leyenda`, `ilegible` o `no-disponible`. Un PNG generado cuenta como inspeccionado una vez abierto y leído. Si una escala, dato o etiqueta es ilegible, pide un detalle o usa una fuente explícita. Evita deducir valores exactos de píxeles o de la descripción de la leyenda.

Si solo está disponible el resumen, indica ese alcance y reserva figuras y métodos para comprobación posterior. Si `text` devuelve `no_extractable_text`, prueba ver la página o consigue una copia con OCR autorizado. Un escaneo, una página vectorial y una página sin texto producen el mismo estado. Verifica un OCR en la imagen original, especialmente nombres científicos, signos, subíndices y unidades. Si el documento está bloqueado, pide páginas o capturas autorizadas. Si la IA carece de visión, entrega la localización de la evidencia para que la persona consulte la imagen. En la lectura guiada espera su confirmación antes de formular la pregunta sobre el panel o la leyenda disponible. Evita atribuir contenido visual a datos extraídos de texto. Los scripts trabajan sobre entradas locales y se limitan a inventariar, extraer o renderizar evidencia.
