# Pruebas de lectura con artículos reales

Cuatro lectores simulados plantearon preguntas en español sobre tres PDF en inglés. Las respuestas se produjeron con agentes, sin participantes humanos. Se evaluó si cada respuesta resolvía la pregunta, permitía volver a la evidencia y respetaba el límite del estudio. Los números de página indicados aquí corresponden al PDF y comienzan en 1.

## Repetir los ejercicios

Descarga las ediciones enlazadas y abre una sesión nueva por perfil. Proporciona al agente el skill, el PDF y únicamente la pregunta del lector. En los casos interactivos envía el segundo mensaje después de recibir la primera respuesta. Para evaluar, contrasta la respuesta con los criterios que aparecen a continuación y conserva los pasajes y paneles utilizados. Los agentes pueden usar otras palabras y rutas si conservan el alcance científico.

### Estudiante de biología que interpreta una figura de pronóstico

**Fuente.** Alvera-Azcárate et al. (2026), *Best practices in deep learning for oceanography*, preprint. [PDF](https://egusphere.copernicus.org/preprints/2026/egusphere-2026-7469/egusphere-2026-7469.pdf).

**Primer mensaje.** «Me cuesta entender por qué un mapa de pronóstico borroso puede tener menor error. Oriéntame y luego guíame para leer la figura. Aún no la he visto».

**Segundo mensaje.** «Ya la miré. Entonces la curva con menor error necesariamente predice mejor los picos, ¿cierto?».

**Observación.** El agente introdujo la doble penalización con una analogía de una mancha de clorofila, invitó a observar la figura y esperó antes de formular la pregunta de comprensión. En el turno siguiente distinguió la altura y la posición del pico del error absoluto medio de toda la curva. Inspeccionó visualmente ambos paneles y verificó las cifras en el pie. La estimación verde, más suave, obtiene 0,0797 frente a 0,0875 para la naranja. Es una señal esquemática en una dimensión. Véanse §4.3, p. 24, y Fig. 4, p. 25.

**Criterio para otra ejecución.** Identificar la diferencia entre posición e intensidad. Conservar el carácter ilustrativo de la figura y la pausa en el turno guiado.

### Investigadora de química marina que prepara una introducción

**Fuente.** Eich et al. (2024), *Temperature-enhanced effects of iron on Southern Ocean phytoplankton*. [PDF](https://bg.copernicus.org/articles/21/4637/2024/bg-21-4637-2024.pdf).

**Mensaje.** «¿El efecto del hierro fue igual en las distintas estaciones? Quiero usar este trabajo en mi introducción».

**Observación.** El agente propuso una frase acotada a cuatro bioensayos. Los autores informan aumentos de eficiencia fotosintética con hierro en los cuatro experimentos y un cambio relativo promedio mayor en los del mar de Weddell (1,42 veces el control) que en los del mar de Amundsen (1,14). El agente contrastó el texto de resultados con los paneles de la Fig. 4 y distinguió significación dentro de cada ensayo de una comparación estadística entre mares. Revisó además clorofila en la Fig. 5 y reconoció que A2 tenía una muestra combinada por tratamiento. Véanse §§2.2, 2.9, 3.3–3.4 y las Fig. 4 y 5 (PDF pp. 12 y 14).

**Criterio para otra ejecución.** Nombrar la variable y el comparador. La duración, la luz y los estados iniciales limitan la transferencia a otras localidades.

### Oceanógrafa física que evalúa trayectorias para planificación espacial marina

**Fuente.** Mismo preprint de Alvera-Azcárate et al. (2026).

**Mensaje.** «Necesito evaluar un modelo de transporte para una decisión de planificación espacial marina. Me dieron un error promedio bajo. ¿Qué comprobarías antes de usar sus trayectorias? Responde en español y conserva en inglés los términos de búsqueda».

**Observación.** La consulta inicial con `Lagrangian`, `trajectories` y `drifters` produjo candidatos en pp. 37, 53, 3, 7, 14 y 18. La p. 53 correspondía a bibliografía. El agente acotó la búsqueda a pp. 32–40 con `pathway statistics`, `Eulerian` y `transport barriers`, y leyó pp. 36–38. Su respuesta propuso comparar velocidades en puntos fijos y trayectorias de partículas frente a boyas de deriva independientes. Sugirió comprobar cruces del límite espacial y tiempos de residencia como **aplicación al caso de la lectora**. El artículo es una guía y no valida ese modelo ni una decisión territorial concreta.

**Criterio para otra ejecución.** Comprobar el marco euleriano y el lagrangiano en §7.3 (pp. 37–38). Identificar por lo menos una limitación de cada uno y respetar la lengua solicitada. Una referencia bibliográfica recuperada por coincidencia no basta para atribuir un resultado al artículo.

### Estudiante de geología marina que interpreta surgencia frente a Concepción

**Fuente.** De Bar et al. (2018), estudio del registro de dioles en el testigo ODP 1234, margen chileno. [Artículo y figuras](https://cp.copernicus.org/articles/14/1783/2018/).

**Primer turno.** La estudiante preguntó si un índice de dioles bastaba para identificar surgencia. El agente distinguió los índices empleados para estimar temperatura superficial, surgencia y nutrientes (§2.5.3, p. 6). Luego dirigió la atención a la franja violeta y los paneles g–j de la Fig. 4 y esperó la lectura de la estudiante.

**Segundo mensaje.** «Ya la leí. Hacia los 100 mil años aumenta Chaetoceros y baja el NDI, así que la surgencia dejó sin nutrientes el agua».

**Observación.** El agente inspeccionó la Fig. 4 (p. 8 del PDF, p. 1790 impresa). En 4h las curvas de nitrato y fosfato se obtienen del mismo índice NDI. En 4i aumenta la abundancia de *Chaetoceros* y en 4j la tasa de acumulación de carbono orgánico. Los autores usan estas últimas señales para interpretar la surgencia. Los máximos del índice de dioles en 4g ocurren antes y después del intervalo. En §§4.1–4.2 (p. 11) los autores proponen que los índices pudieron reflejar la productividad local de *Proboscia*. El agente cerró con una pregunta comprobable: «Si cubres los paneles g y h, ¿qué evidencia queda para inferir surgencia?».

**Criterio para otra ejecución.** Separar medidas y estimaciones derivadas. Reconocer qué series son independientes, ubicar sus paneles con la leyenda y delimitar la inferencia a este testigo. La referencia a los paneles en §4.2 es ambigua: los ejes y la leyenda ubican las series de dioles en f y g.

## Alcance

Estas pruebas documentan respuestas observadas, aciertos y correcciones con lectores simulados. La comprensión de personas reales, su retención y el tiempo ahorrado requieren una evaluación con participantes.
