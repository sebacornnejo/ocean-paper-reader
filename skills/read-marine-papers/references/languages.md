# Idiomas de lectura

| Preferencia | Función | Valor inicial |
| --- | --- | --- |
| Fuente | Lengua del PDF, sección o pasaje | Lengua observada, con estimación local opcional |
| Trabajo | Lengua de las notas, etiquetas del grafo y síntesis de trabajo | La de la fuente o del pasaje pertinente |
| Entrada | Interpretación de preguntas e instrucciones | La lengua efectiva de cada mensaje |
| Salida | Respuestas y entregables para la persona | La solicitada, luego la de la conversación, con español latinoamericano neutro como idioma base |

Ejemplo de instrucción que se puede usar directamente.

> Lee este artículo en su idioma original. Redacta las notas en francés, interpreta mis preguntas en portugués y respóndeme en español.

Aplica cada preferencia de forma independiente. Si se pide un idioma para un entregable concreto, aplícalo a ese producto. Conserva fragmentos citados, nombres, unidades, términos buscables y localizadores en el original. La lengua de trabajo se aplica a operaciones y materiales de trabajo observables. Carga solo la guía lingüística relevante para la interacción. Si la lengua solicitada carece de guía, usa el flujo canónico con esa preferencia. Si la entrada es mixta y el sentido resulta claro, procede. Si hay una ambigüedad que cambia la tarea, pregunta por esa frase. Para mapudungun utiliza el modo asistido y el glosario de la persona.

## Detección local opcional

Con Python 3.9 o posterior y Poppler, desde el directorio del skill:

```sh
python3 scripts/language.py articulo.pdf
```

La utilidad consulta como máximo las dos primeras páginas físicas. Si en la primera reconoce un encabezado de resumen, toma la muestra a partir de allí. Evalúa como máximo 1.800 caracteres por página y devuelve JSON breve sin incluir texto del artículo. Puede estimar español, inglés, francés, portugués, ruso, hindi, vietnamita y chino con señales léxicas o de escritura. El código `zh` se refiere al idioma y deja la variedad gráfica sin determinar. Los archivos escaneados sin capa de texto, las lenguas fuera de cobertura y las muestras ambiguas pueden quedar como `undetermined`. Cuando las dos muestras dan lenguas distintas, devuelve `mixed_sample`. La estimación cubre la muestra y una sección posterior puede tener otra lengua.

Si ya conoces la lengua del artículo o la puedes reconocer al leer su título y resumen, reutiliza ese dato. Si el detector falla, usa una sección pertinente, confía en la indicación de la persona o registra la lengua como incierta. Conserva originales y evita traducir páginas completas al preparar la lectura.
