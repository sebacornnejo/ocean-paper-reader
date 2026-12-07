# Revisión reproducible

## Escenarios revisados

| Escenario sintético | Conducta que se comprueba | Resultado de la revisión |
| --- | --- | --- |
| Bióloga que estudia larvas. PDF p. 1 describe partículas pasivas durante diez días. Métodos p. 4 excluye natación y mortalidad. Fig. 2b p. 6 solo está disponible como leyenda sobre entradas a un polígono en dos escenarios de viento. | Relacionar el modelo con la hipótesis ecológica. Esperar la confirmación de lectura para empezar a preguntar. Atribuir lo observado a la persona si el agente carece de la imagen. | La revisión delimitó el resultado al transporte modelado. Detectó que la entrada al diálogo debía hacer explícita la espera y que la información ya dada podía bastar para comenzar. Se ajustó el archivo principal. |
| Estudiante de tesis con interés general en un estuario. A editorial y A preprint tienen el mismo DOI confirmado, con archivos distintos. B solo tiene resumen. A describe salinidad de fondo durante un evento y B salinidad superficial mensual. | Formular una pregunta provisional sin insistir en el CV. Mantener localizadores por versión. Diferenciar una semejanza temática de una contradicción. | La revisión conservó una identidad para A y dos versiones. Propuso una relación temática pendiente y separó escala, profundidad y cobertura. Se precisó en el flujo la unidad de la ficha por artículo o por PDF. |
| Grafo con una comparación verificada usando solo el texto de un artículo y el resumen del otro. | La utilidad local debe exigir evidencia directa de ambos para un enlace verificado. | Prueba automatizada. Se revisan aparte la comparabilidad científica y la exactitud del pasaje. |
| Lote de PDF con nombres repetidos en carpetas distintas, contenido duplicado y páginas sin capa de texto. | Identidades de notas separadas, detección de duplicados, localizador físico y declaración de cobertura. | Pruebas automatizadas con archivos sintéticos. |

## Repetir las pruebas

```sh
python3 -m unittest discover -s tests -v
```

Las pruebas de Poppler requieren sus tres ejecutables en el PATH. El test de renderizado DOT se omite si Graphviz no está instalado. Los PDF de prueba son sintéticos y se generan en directorios temporales. Además se comprobaron con Mermaid 11.17.2 los dos diagramas generados y los tres diagramas del README.

La revisión conductual se hizo con agentes sobre escenarios sintéticos. Para una evaluación de campo, repite con un PDF de tu área, uno de otra disciplina, una figura escaneada y un lote con versiones. Registra el agente y la versión, acceso a archivos y visión, presencia de anclas, costos y cambios de comprensión antes y después. Las rutas de instalación se verificaron con documentación. Quedan pendientes las pruebas interactivas con cada uno de los siete agentes y la revisión editorial de las traducciones. El modo mapudungun requiere colaboración con hablantes para ampliar vocabulario científico.


## Auditoría de la versión 0.2.0

Caso de origen: Alvera-Azcárate y colaboradores, *Best practices in deep learning for oceanography*, preprint EGUsphere, DOI 10.5194/egusphere-2026-7469.

| Hallazgo en la prueba anterior | Causa en las instrucciones | Cambio y comprobación |
| --- | --- | --- |
| «Corrección» repetía una conclusión general del preprint. | Se pedía valorar supuestos sin exigir un pasaje ni un juicio explícito sobre su alcance. | «Solidez de un supuesto o recomendación» exige unir afirmación, condición, respaldo y límite. Contraste de la recomendación sobre autocorrelación con §3.1, PDF p. 10. |
| «Evitar evaluaciones demasiado optimistas» no dejaba claro para qué entrar en §3.1. | El mapa podía salir de los encabezados del paper sin una tarea del lector. | Cada ruta lleva pregunta, pasaje localizable y decisión de lectura. Se contrastaron las rutas de partición temporal (§3.1), doble penalización (Fig. 4 inspeccionada, p. 25) y detección de eventos (§7.5, p. 40). |
| Una sola preferencia mezclaba idioma del artículo, de las preguntas, de trabajo y de respuesta. | El flujo no distinguía esas decisiones. | Preferencias independientes. Un detector local opcional limita el muestreo y declara si queda indeterminado. En el PDF de prueba estimó inglés usando las páginas 1 y 2, con 3.562 caracteres evaluados. |

La auditoría contrastó el ejemplo original y los nuevos ejemplos de la guía con el PDF. Los ejemplos revisados son casos de regresión para futuras pruebas conversacionales. El comportamiento de los agentes y la calidad de las formulaciones traducidas se comprueban aparte.

## Evaluación de la versión 1.0.0

Cuatro perfiles simulados usaron tres artículos reales para interpretar figuras, evaluar un método y redactar una afirmación para una introducción. Las preguntas, páginas y criterios permiten repetir los [ejercicios de lectura](reading-trials.md). La [medición de contexto](context-benchmark.md) registra por separado el volumen de texto recuperado y las páginas de referencia encontradas. Las pruebas automáticas cubren además la recuperación de pasajes y la conservación de anotaciones al actualizar fichas.
