# Flujos y productos de lectura

## Perfil mínimo y memoria

Usa un mapa de conocimientos durante la sesión: objetivo, disciplina, etapa, regiones/sistemas familiares, métodos conocidos, dudas y lengua. Para explicar una técnica, enlaza **pregunta → insumos → operación → salida → interpretación → condición y límite**. Conserva el nombre real del método y aumenta el detalle según la respuesta. Incluye lo que la persona ya sabe y permite corregir supuestos sobre su experiencia. Si pide guardar el perfil, confirma el alcance y guarda solo los datos académicos necesarios en un archivo privado fuera de los productos compartibles.

## Convertir el interés en una ruta

El propósito es lo que la persona quiere hacer con el artículo. Puede querer entender una técnica, decidir si la aplica, interpretar una figura, evaluar un resultado o fundamentar un texto. Un tema como «remolinos» indica el objeto de interés y deja abierta la tarea. Devuelve una interpretación breve y, si cambia la ruta, pregunta por el producto o la decisión que quiere alcanzar. Ante una pregunta ya concreta, actúa directamente.

Construye cada fila desde algo localizable en el artículo. Sigue el orden **pregunta del lector → pasaje o figura → qué podrá entender, decidir o hacer**. Incluye página física y sección o panel cuando estén disponibles. Usa una condición explícita si la aplicación a su caso todavía es hipotética. Cuando falte contexto, indica que son rutas posibles y elige una para comenzar explicando por qué. Evita rótulos de jerga sin objeto, como «evitar evaluaciones optimistas». 

| Pregunta que puede traer el lector | Dónde empezar | Qué se lleva |
| --- | --- | --- |
| Estoy entrenando con datos de varios años. ¿Cómo pruebo si mi modelo funcionará el año próximo? | PDF pp. 9–10, §3.1, del preprint de Alvera-Azcárate y colaboradores | Un criterio para elegir un período de prueba que represente el uso previsto y revisar qué muestras cercanas pueden compartir información. |
| Mi pronóstico desplaza un remolino. ¿Cómo afecta eso a la puntuación? | PDF p. 25, Fig. 4, del mismo preprint | Una explicación de por qué un desplazamiento suma error en la ubicación real y en la pronosticada. La figura es un ejemplo idealizado. |
| ¿Cómo compruebo si el modelo reproduce remolinos u olas de calor? | PDF p. 40, §7.5, del mismo preprint | Criterios para definir un evento y evaluar detecciones, omisiones y falsas alarmas. |

Para «Solidez de un supuesto o recomendación», muestra la cadena **recomendación localizada → condición → tipo de respaldo leído → alcance o comprobación pendiente**. Por ejemplo, en §3.1 (PDF p. 10) los autores recomiendan considerar bloques de tiempo o regiones enteras cuando la separación aleatoria deje muestras correlacionadas a ambos lados. Su argumento parte de esa autocorrelación y del uso futuro que se quiere representar. La sección permite explicar el riesgo de una puntuación inflada. La separación necesaria para un conjunto concreto queda por comprobar con sus dependencias y objetivo operativo.

## Una carpeta de PDF

Con Python disponible, prepara las fichas pendientes y el índice con la [utilidad de fichas](cards.md). Conserva las anotaciones al reanudar. Para español o inglés elige la plantilla correspondiente; en otra lengua adapta sus campos al completar la ficha.

1. Inventaría rutas, identifica duplicados binarios con huella y comprueba versiones por DOI, título, autoría y año. Hojas suplementarias, erratas y preprints requieren identificar su vínculo y versión. Dos archivos distintos pueden corresponder al mismo artículo. Registra los omitidos y el motivo.
2. Usa título, resumen y metadatos accesibles para criba. Registra una razón breve por artículo vinculada al objetivo y la cobertura por documento. Para una selección, verifica los primeros y revisa una muestra por debajo del umbral y una desviación temática. No atribuyas calidad a una posición o a las citas. Si el encargo es un Markdown por PDF, genera uno por archivo sin excluirlo por puntuación. Para duplicados, genera una remisión. Para fallos, crea una ficha mínima con el estado. Si pide una ficha por artículo, agrupa las versiones bajo una misma identidad y conserva localizadores específicos por versión.
3. Profundiza solo donde lo pida el objetivo. Extrae rangos o páginas concretas, agrupa trabajo en tandas ajustadas al entorno y conserva huella, archivo, versión, evidencia localizada, pasada y pendientes. Reusa una nota si coinciden la fuente, la versión, la lengua, el objetivo y la profundidad pertinente. Respeta ediciones previas, revisa conflictos y nunca sobrescribas archivos de la persona sin autorización.
4. Entrega un índice navegable que enlace los Markdown, declare cobertura por artículo y cuente procesados, duplicados y pendientes. Si se solicitó un reporte, enlaza los comprobantes desde el reporte. Si se interrumpe, usa el índice como estado de reanudación.

Una estructura editable cuando se solicitan varios productos es `indice.md`, `articulos/<id-estable>.md`, `bitacora.md`, `reporte.md` y `grafos/`. Prefiere DOI normalizado para identificar el trabajo y una etiqueta de versión o huella corta para archivos distintos. Mantén IDs estables aunque se traduzcan títulos. Usa rutas relativas seguras y conserva la relación explícita entre cada nota y su fuente.

## Buscar contexto o preparar una introducción

- Aclara pregunta, región, intervalo, unidad de análisis y objetivo. Empieza con el PDF, sus referencias y unos pocos términos originales y en la lengua de trabajo. Registra consultas y fecha. Al buscar un estado del arte usa varias semillas y fuentes complementarias, referencias hacia atrás y trabajos que las citan si el servicio lo permite. Busca también un trabajo discrepante o de otro contexto. Deja explícita la cobertura.
- Verifica identidad y versión en DOI, editorial o repositorio. Identifica si se leyó el texto completo, resumen, ficha bibliográfica o una cita indirecta. Usa las citas hacia delante para descubrir, y el texto leído para comparar. Una cita en bibliografía sustenta un enlace de citación, no la interpretación citada. Respeta los límites de acceso.
- Por cada candidato útil, crea una minificha de relevancia, cobertura y anclas. Señala concordancias, extensiones o desacuerdos solo contrastando pasajes de ambos trabajos. Haz comparable primero el diseño, el rango espacial/temporal, la métrica y la incertidumbre. Si un trabajo solo se conoce por el resumen, delimita qué comparación permite y qué queda por comprobar.
- En un borrador de introducción, arma párrafos por afirmación y enlaza la evidencia que respalda cada una. Explicita discrepancias y vacíos. Los huecos bibliográficos quedan como pendientes, sin DOI, títulos ni citas inventadas. Describe la búsqueda como exploratoria salvo que exista un protocolo y se hayan documentado búsqueda, selección y exclusiones.

## Ficha individual

Usa estos campos como plantilla adaptable. Mantén un enlace o una ruta de fuente por ficha.

| Campo | Contenido |
| --- | --- |
| Identidad y acceso | Cita, DOI o URL si existe, versión, cobertura y pasada |
| Para qué lo leo | Objetivo acordado, relevancia y siguiente decisión |
| Cinco Cs | Categoría, contexto, solidez de un supuesto o recomendación con ancla y límite, contribución y claridad |
| Pregunta, hallazgo y límite | Qué se estudia, qué reportan y hasta dónde llega |
| Evidencia | Afirmación → fuente y localizador → cobertura y alcance |
| Método y visual decisivo | Puente desde la disciplina de la persona, figura/panel y estado de inspección |
| Supuestos y pendientes | Incertidumbres, prerrequisitos y próxima lectura |
| Conexiones | Hipótesis de transferencia, referencias verificadas y temas por buscar |

Ejemplo de localizador: `Fuente A, PDF p. 7 (impresa 132), Fig. 3b, leyenda y § Métodos`. Los números de ejemplo son ilustrativos.

## Bitácora y reporte

- **Bitácora.** Registra fecha, sesión, artículo, pasada, sección o panel, pregunta, respuesta o hipótesis de la persona, comprobación anclada, cómo cambió su interpretación y siguiente paso. Distingue autoría, registro de lectura y duda abierta. Escribe solo aquello que la persona pide dejar registrado.
- **Reporte.** Empieza con la pregunta que motivó la lectura y una síntesis provisional o final con cobertura. Después relaciona las afirmaciones con fuentes, discute desacuerdos y límites, y lista próximos pasos. Incluye el índice de fichas, los grafos y bibliografía cuando se soliciten. Conserva los localizadores cuando el reporte salga de la sesión.
