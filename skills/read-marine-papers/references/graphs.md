# Grafos de lectura

Usa un grafo interno para recorrer un argumento y uno bibliográfico para documentar relaciones entre artículos. Construye los datos desde anclas consultadas en las pasadas. Al explicar una figura, enlaza su nodo de evidencia con la afirmación precisa que respalda o limita. Cuando la pregunta es bibliográfica, anota por separado una cita, una comparación y una hipótesis del lector.

1. Elige una pregunta que el grafo deba responder. Selecciona solo los nodos y las conexiones necesarios.
2. Registra cada enlace con dirección, relación, estado y anclas. Conserva los identificadores entre sesiones y acompaña el grafo con la ficha o el índice que los asocia a DOI, versión y ruta.
3. Conserva el JSON con sus anclas junto con la vista de lectura. Si el agente solo dispone de Markdown, puede reproducir los enlaces como tabla de origen, destino, relación, estado y anclas.

## Ejecutar

Desde la carpeta que contiene `SKILL.md`, con Python 3 y el JSON en el directorio de trabajo:

```sh
python3 scripts/graph.py lectura.json --check
python3 scripts/graph.py lectura.json --format mermaid --output lectura.mmd
python3 scripts/graph.py lectura.json --format dot --output lectura.dot
python3 scripts/graph.py lectura.json --format json --output lectura-ordenada.json
```

En Windows puedes reemplazar `python3` por `py -3`. Sin `--output`, el comando escribe UTF-8 en la salida estándar. Los destinos existentes se preservan. El validador sale con código 2 ante un JSON inválido, un dato incompatible con el esquema o un error de archivos. Inserta Mermaid en un bloque marcado `mermaid`. Para grafos grandes, usa DOT con Graphviz o una tabla que preserve las anclas. Al escribir una ficha, presenta solo el subgrafo que responde a la pregunta.

## Contrato

- `version` vale `1`. `kind` vale `paper` o `literature`. Solo `paper` requiere un campo superior `paper` con el identificador de esa edición.
- Cada nodo tiene `id`, `type` y `label`. Usa identificadores ASCII estables y etiquetas en el idioma de lectura. Un grafo interno admite `question`, `method`, `data`, `evidence`, `claim`, `assumption`, `limitation` u `open_question`. El grafo bibliográfico admite nodos `paper`.
- Cada arista tiene `source`, `target`, `relation`, `status` y un arreglo no vacío `anchors`. Las relaciones internas son `addresses`, `uses`, `produces`, `supports`, `qualifies`, `assumes`, `limits`, `motivates` y `challenges`. Las bibliográficas son `cites`, `agrees_with`, `extends`, `contradicts` y `related_to`. Una flecha `A → B` expresa, por ejemplo, que A cita a B o que la evidencia A apoya la afirmación B.
- Una ancla tiene `paper`, `location` y `basis`. Usa, por ejemplo, `p. PDF 8, Fig. 3b y su pie`, `§2.1, párr. 2` o `registro DOI, campo References`. Las bases son `full_text`, `visual`, `abstract`, `metadata` y `secondary`. En un grafo interno las anclas pertenecen al artículo de cabecera. En uno bibliográfico pertenecen a los artículos de los extremos. Acompaña anclas secundarias con la procedencia en la ficha.
- Usa `verified` tras cotejar la conexión con fuentes directas. En el grafo interno requiere al menos un ancla `full_text` o `visual`. En bibliografía, `cites` requiere evidencia directa del artículo que cita. Las comparaciones y `related_to` requieren al menos un ancla directa de cada uno de los dos artículos. Una coincidencia temática sirve para proponer una lectura, y un empate o una diferencia entre estudios con escalas distintas requiere contextualización antes de llamarlo acuerdo o contradicción.
- Usa `provisional` cuando hay evidencia parcial o las condiciones de la comparación siguen abiertas. Usa `unverified` para una conexión sugerida aún por cotejar. Ambos estados requieren una pista localizada, como el resumen o un registro de metadatos. Para una posible comparación entre artículos con cobertura insuficiente, registra el tema con `related_to` y la hipótesis en la bitácora. Si no existe una pista rastreable, guarda solo la pregunta.

El script comprueba la estructura y la presencia de anclas, conserva la dirección declarada y renderiza las relaciones explícitas. El sentido científico de una arista y su estado dependen de la revisión de quien leyó y contrastó las fuentes. La etiqueta del diagrama incluye el estado y las líneas discontinuas señalan conexiones pendientes. El JSON conserva los localizadores originales. Mermaid adapta algunos símbolos tipográficos para que las etiquetas sigan siendo texto.

## Ejemplo interno ficticio

```json
{
  "version": 1,
  "kind": "paper",
  "paper": "frente-a",
  "nodes": [
    {"id": "pregunta", "type": "question", "label": "¿Cambia la turbidez al cruzar el frente?"},
    {"id": "metodo", "type": "method", "label": "Transectos repetidos"},
    {"id": "panel-b", "type": "evidence", "label": "Fig. 2b · Distribución de turbidez"},
    {"id": "afirmacion", "type": "claim", "label": "Diferencia observada durante el muestreo"}
  ],
  "edges": [
    {"source": "metodo", "target": "pregunta", "relation": "addresses", "status": "verified",
     "anchors": [{"paper": "frente-a", "location": "p. PDF 3, Métodos §2.1", "basis": "full_text"}]},
    {"source": "metodo", "target": "panel-b", "relation": "produces", "status": "verified",
     "anchors": [{"paper": "frente-a", "location": "p. PDF 5, Fig. 2b y pie", "basis": "visual"}]},
    {"source": "panel-b", "target": "afirmacion", "relation": "supports", "status": "verified",
     "anchors": [{"paper": "frente-a", "location": "p. PDF 5, Fig. 2b", "basis": "visual"}]}
  ]
}
```

## Ejemplo bibliográfico ficticio

```json
{
  "version": 1,
  "kind": "literature",
  "nodes": [
    {"id": "frente-a", "type": "paper", "label": "Turbidez en un frente estuarino"},
    {"id": "frente-b", "type": "paper", "label": "Transectos en dos estaciones"}
  ],
  "edges": [
    {"source": "frente-b", "target": "frente-a", "relation": "cites", "status": "verified",
     "anchors": [{"paper": "frente-b", "location": "p. PDF 11, Bibliografía [17]", "basis": "full_text"}]},
    {"source": "frente-b", "target": "frente-a", "relation": "extends", "status": "provisional",
     "anchors": [{"paper": "frente-a", "location": "p. PDF 3, §2.1", "basis": "full_text"},
                 {"paper": "frente-b", "location": "Resumen, objetivo estacional", "basis": "abstract"}]}
  ]
}
```
