# Crear fichas de lectura por carpeta

Desde el directorio que contiene `SKILL.md`, ejecuta el siguiente comando con Python 3.9 o posterior.

```sh
python3 scripts/cards.py ./corpus --out ./lecturas
```

Las fichas y el índice se crean en español por defecto. Para generarlos directamente en inglés, agrega `--language en`. Puedes generar ambas versiones en la misma carpeta. Las fichas en inglés terminan en `.en.md` y cada índice enlaza las fichas de su idioma. Para otro idioma de salida, crea las fichas en un directorio propio y pide al asistente que traduzca sus encabezados y los del índice, conserve los enlaces y complete la lectura en el idioma solicitado.

Usa dos carpetas separadas. La utilidad recorre los PDF del corpus, calcula su huella SHA-256 y genera una ficha Markdown pendiente por archivo. Devuelve una línea JSON con la ruta del índice, las cantidades de fichas nuevas y existentes, las copias binarias y los problemas de inventario. Usa esa ruta para abrir el índice más reciente. El límite predeterminado es de 1.000 archivos y 512 MiB por archivo. Puedes ajustarlo con `--max-files` y `--max-file-mib`.

El índice enlaza las fichas y, cuando las carpetas están en el mismo volumen, los PDF. Las rutas y los nombres pueden contener información privada. Revisa el índice antes de compartirlo. Una coincidencia binaria aparece identificada en el índice. Las distintas versiones de un mismo trabajo requieren comprobar el DOI y el contenido. Un archivo demasiado grande, ilegible o modificado durante el inventario queda pendiente de identificación. Los directorios ilegibles aparecen en el índice y los enlaces simbólicos se omiten.

Si vuelves a ejecutar el comando, se conservan las fichas editadas. Un cambio de contenido genera una ficha con otra huella y un índice nuevo. Una nueva ruta de origen genera una ficha independiente, incluso si el contenido ya existía. Los índices anteriores y sus notas siguen disponibles como historial. Cada enlace al PDF abre la versión actual de esa ruta. Para reutilizar una nota antigua, compara su huella con el archivo actual. Si cambia la colección o se interrumpe una ejecución, vuelve a ejecutar el mismo comando. Comprueba la ruta del índice que devuelve la ejecución completada. La creación de archivos usa enlaces duros en el directorio de destino para evitar sobrescrituras concurrentes. Si el sistema de archivos carece de esta capacidad, usa otro directorio de salida.

El script prepara el inventario y los campos iniciales. Para completar cada lectura, verifica la fuente y su versión, formula la pregunta del lector, revisa el material correspondiente a la pasada elegida y registra afirmaciones con sus localizadores. Distingue en el informe las fichas leídas, parciales y pendientes. Para una ficha por obra, agrupa las versiones después de verificar su identidad.
