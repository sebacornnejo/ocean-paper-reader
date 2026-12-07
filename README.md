# Ocean Paper Reader

[Español](#espanol) · [English](#english) · [Fuentes originales](#fuentes-originales) · [Original sources](#original-sources)

**Idiomas / Languages** · Español, English, français, русский, 简体中文, Tiếng Việt, हिंदी y mapudungun (modo asistido / assisted mode). [Preferencias / Language settings](skills/read-marine-papers/references/languages.md).

<a id="espanol"></a>

# Leer artículos de ciencias del mar

<img src="skills/read-marine-papers/assets/icon.png" width="112" alt="Cuaderno abierto con un remolino oceánico" />

**by Anarcomedia** · Versión 1.0.0

Skill para explorar, discutir y documentar artículos científicos desde la experiencia de quien los lee. Sirve para pasar de un PDF en inglés a una explicación en español latinoamericano neutro, estudiar la figura que sostiene un resultado o transformar una carpeta de artículos en fichas Markdown, una bitácora y un grafo con fuentes.

## Empezar

1. Copia [`skills/read-marine-papers/`](skills/read-marine-papers/) a la carpeta de skills de tu agente. Mantén juntos el archivo principal, sus referencias y sus scripts.
2. Pídele al agente que use `read-marine-papers` y dale el PDF, un DOI, un enlace o una carpeta. Si necesita conocer mejor tu contexto, te ofrecerá compartir un CV, un resumen académico o unas líneas sobre tu área y tu objetivo. Si ya compartiste esos datos, puede comenzar con esa información.
3. Elige entre una orientación, una lectura guiada, un análisis en profundidad o un producto escrito. Puedes cambiar de ruta durante la conversación.

| Quiero… | Ejemplo |
| --- | --- |
| Entender un artículo de otra disciplina | «Soy bióloga. Explícame este PDF. ¿Para qué utilizaron el modelo y qué aporta a mi pregunta sobre larvas?» |
| Aprender de una figura | «Guíame por el panel 2b. Espera a que te diga que lo leí y hazme una pregunta a la vez.» |
| Reconstruir un método | «Trabajo con química estuarina. Ayúdame a reconstruir cómo calcularon el término de mezcla y contrástalo con el suplemento.» |
| Convertir una carpeta en notas | «Haz una ficha Markdown por PDF de esta carpeta. Crea un índice y identifica las distintas versiones.» |
| Preparar una introducción | «Busca qué sostiene la relación entre remolinos y nutrientes en la región del artículo. Registra la búsqueda y crea un grafo con anclas.» |
| Convertir una discusión en un reporte | «Guarda las preguntas, cómo cambió mi interpretación, la figura decisiva y las referencias que todavía tengo que leer.» |

El perfil es opcional. En un proyecto compartido, usa un perfil breve de trabajo y conserva el CV fuera del repositorio. Las capacidades de archivos, visión, web y shell dependen del agente y del entorno.

<a id="fuentes-originales"></a>

## Fuentes originales

- **S. Keshav (2007).** *How to Read a Paper*. Propone la lectura en tres pasadas y las cinco C de la primera pasada. [Artículo y DOI](https://doi.org/10.1145/1273445.1273458) · [PDF del autor, revisado en 2016](https://svr-sk818-web.cl.cam.ac.uk/keshav/papers/07/paper-reading.pdf).
- **S. Keshav y Yashar Ganjali (2026).** *How to Read a Paper Using AI*. Adapta las tres pasadas al trabajo con IA e incluye un ejemplo completo en el apéndice. [Manuscrito en PDF](https://svr-sk818-web.cl.cam.ac.uk/keshav/images/Reading_Paper_Using_AI.pdf#page=1).
- **S. Keshav (2026).** *How to Read a Paper Using AI*. Entrada del autor que presenta el método, un ejemplo y sus límites. [Blog del autor](https://svr-sk818-web.cl.cam.ac.uk/keshav/blog/posts/2026-12-04-how-to-read-a-paper-using-ai.html).

El [documento de método](docs/method.md) vincula las secciones de cada fuente con las decisiones del skill para ciencias del mar.

## Arquitectura

```mermaid
flowchart TD
    Intake["Artículo o carpeta + perfil y propósito"] --> P1["1 · Converger: cinco Cs y contexto"]
    P1 --> Direct["Orientación o criba"]
    P1 --> P2["2 · Enfocar: leer, preguntar, comprobar"]
    P2 --> P3["3 · Divergir: reconstruir y contrastar"]
    P1 --> Evidence["PDF y visuales seleccionados"]
    P2 --> Evidence
    P3 --> Record["Fichas, bitácora, reporte y grafos"]
    Direct --> Record
    Record --> Library["Biblioteca de lectura autorizada"]
    Library --> P1
```

| Archivo o carpeta | Qué modificar |
| --- | --- |
| [SKILL.md](skills/read-marine-papers/SKILL.md) | Preguntas de entrada, rutas, tres pasadas y reglas comunes de evidencia |
| [domains.md](skills/read-marine-papers/references/domains.md) | Puentes entre física, biología, química y geología, incluidos remolinos y Río de la Plata |
| [workflows.md](skills/read-marine-papers/references/workflows.md) | Biblioteca, lote, ficha, bitácora, reporte y revisión bibliográfica |
| [locales](skills/read-marine-papers/references/locales/) | Lengua y formulación de la conversación |
| [pdf.md](skills/read-marine-papers/references/pdf.md) y [scripts](skills/read-marine-papers/scripts/) | Inventario, lectura selectiva y recorte de paneles |
| [graphs.md](skills/read-marine-papers/references/graphs.md) | Contrato de datos, tipos de aristas y renderizado local |
| [Método y fuentes](docs/method.md) | Correspondencia con Keshav y Ganjali, decisiones y límites |

### Grafos de lectura y bibliografía

```mermaid
flowchart TD
    Q["Pregunta científica"] --> C["Afirmación"]
    M["Método"] --> E["Evidencia: figura o tabla"]
    E --> C
    S["Supuesto"] --> M
    L["Límite"] --> C
```

```mermaid
flowchart LR
    A["Artículo A"] -->|"cita · sección Referencias"| B["Artículo B"]
    A -.->|"comparación pendiente · falta texto"| C["Artículo C"]
    B -->|"extiende · anclas de B y D"| D["Artículo D"]
```

Estos grafos ilustran relaciones posibles. En una lectura real, el JSON conserva fuente, localizador y estado por arista. El script comprueba estructura y genera Mermaid o DOT. La lectura de los pasajes sustenta las relaciones. Una ficha de un solo artículo funciona también sin grafo.

## Agentes compatibles

Rutas documentadas consultadas el 6 de diciembre de 2026. Copia `read-marine-papers/` **dentro** de la ruta elegida. La documentación acredita el descubrimiento de paquetes. La revisión de esta versión cubre los archivos, herramientas y escenarios, y deja pendiente la ejecución interactiva en los siete agentes.

| Agente | Ruta de proyecto o personal | Invocación |
| --- | --- | --- |
| [Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) | `.agents/skills/` o `~/.agents/skills/` | `$read-marine-papers` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` o `~/.claude/skills/` | `/read-marine-papers` |
| [Antigravity CLI, agy](https://antigravity.google/docs/skills/) | `.agents/skills/` o `~/.gemini/antigravity-cli/skills/` | `/read-marine-papers` |
| [OpenCode](https://opencode.ai/docs/skills) | `.opencode/skills/` o `~/.config/opencode/skills/` | `@read-marine-papers` |
| [Hermes Agent](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills) | `.hermes/skills/` en un proyecto después de revisarlo y habilitar su confianza, o `~/.hermes/skills/` | `/read-marine-papers` |
| [OpenClaw](https://docs.openclaw.ai/tools/skills) | `<workspace>/skills/` o `~/.openclaw/skills/` | `/skill read-marine-papers` |
| [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md) | `.dsh/skills/`, `.agents/skills/` o `~/.dsh/skills/` | `/read-marine-papers` con el componente `tool-skill` del harness en vista previa |

Si un entorno carece de descubrimiento, pídele que lea [SKILL.md](skills/read-marine-papers/SKILL.md) y abra las referencias que necesite. Si carece de visión, el asistente trabaja con el pie y el texto con ese alcance explícito. Para las utilidades locales necesitas Python 3.9 o posterior y, para extraer o renderizar PDF, Poppler (`pdfinfo`, `pdftotext`, `pdftoppm`). La búsqueda complementaria usa la web del agente cuando está disponible. Los scripts funcionan localmente.

## Idiomas y costo de contexto

La versión principal usa español latinoamericano neutro. Hay guías completas compactas en [inglés](skills/read-marine-papers/references/locales/en.md), [francés](skills/read-marine-papers/references/locales/fr.md), [ruso](skills/read-marine-papers/references/locales/ru.md), [chino simplificado](skills/read-marine-papers/references/locales/zh-Hans.md), [vietnamita](skills/read-marine-papers/references/locales/vi.md) e [hindi](skills/read-marine-papers/references/locales/hi.md). [Mapudungun](skills/read-marine-papers/references/locales/arn.md) tiene un modo asistido que acepta preferencias de grafemario y glosarios de la comunidad. Su terminología científica queda pendiente de revisión por hablantes. Las demás guías también están pendientes de revisión editorial por hablantes.

Puedes elegir por separado la lengua en que se interpretan tus preguntas, la de las notas de trabajo y la de las respuestas. El idioma de las notas sigue por defecto el del artículo, y el español es el idioma base de la interacción. El detector local opcional usa como máximo dos páginas y entrega un código sin copiar el texto a la conversación. [Preferencias y comando](skills/read-marine-papers/references/languages.md). En un lote hace primero una criba compacta y vuelve a páginas o paneles decisivos. Cuando rehace una nota puede reutilizar el inventario y las anclas si coinciden versión y objetivo. La reducción efectiva de tokens depende del agente, la conectividad, la longitud de los documentos y el nivel de detalle.

## Herramientas locales de la versión 1.0.0

Para una pregunta puntual, el agente puede buscar pasajes por términos del artículo y abrir únicamente las páginas candidatas. Para una carpeta, puede crear un índice y fichas pendientes antes de iniciar la lectura científica. Ambos procesos se ejecutan localmente con Python. [Búsqueda de pasajes](skills/read-marine-papers/references/passages.md) · [Fichas por lote](skills/read-marine-papers/references/cards.md).

La evaluación incluye lectores simulados, artículos reales, revisión de figuras y una medición reproducible del tamaño del contexto. [Casos de lectura](docs/reading-trials.md) · [Medición de contexto](docs/context-benchmark.md).

## Verificar y distribuir

Desde la raíz del paquete, ejecuta `python3 -m unittest discover -s tests -v`. Los escenarios y el alcance de la revisión están en [docs/review.md](docs/review.md). Para probar el diálogo, instala el directorio del skill en el agente que usas y repite los ejemplos con un PDF propio.

Para instalar desde GitHub, usa este comando.

```bash
npx skills add sebacornnejo/ocean-paper-reader --skill read-marine-papers
```

Para Antigravity y DeepSeek Harness están documentadas las rutas de copia manual. El directorio de skills.sh recoge instalaciones mediante telemetría agregada; su aparición se puede comprobar después de que haya instalaciones registradas. [CLI de skills](https://github.com/vercel-labs/skills) · [FAQ de skills.sh](https://www.skills.sh/docs/faq).

---

<a id="english"></a>

# Read marine science papers

**by Anarcomedia** · Version 1.0.0

An agent skill for reading, discussing and documenting marine science papers. It adapts to the reader's research question and background. Use it to understand an unfamiliar method, inspect a figure, or turn a folder of articles into Markdown reading cards, a log and a graph linked to sources.

## Get started

1. Copy [the skill folder](skills/read-marine-papers/) into your agent's skills directory. Keep the main instructions, references and scripts together.
2. Ask the agent to use `read-marine-papers` with a PDF, DOI, URL or folder. Give it a few lines about what you study and what you want to learn. An academic CV or publication list is optional.
3. Choose a short orientation, guided reading, a closer look at the methods, or a written output. You can switch as you go.

| Goal | Example prompt |
| --- | --- |
| Understand a paper outside my field | “I study marine larvae. What did the transport model estimate, and how does that relate to my question?” |
| Read a figure | “Guide me through panel 2b. Wait until I've read it, then ask one question at a time.” |
| Reconstruct a method | “Help me trace the estuarine mixing calculation and compare it with the supplement.” |
| Process several papers | “Make one Markdown card per PDF, build an index and identify separate versions.” |
| Prepare a literature review | “Find evidence about eddies and nutrients in this region. Log the search and build a graph with source locations.” |
| Document a discussion | “Record how my interpretation changed, which figure mattered and which references I still need to read.” |

File access, vision, shell execution and browsing depend on the agent. Keep personal CVs outside shared repositories.

<a id="original-sources"></a>

## Original sources

- **S. Keshav (2007).** *How to Read a Paper*. Introduces the three-pass reading method and the five Cs of the first pass. [Article and DOI](https://doi.org/10.1145/1273445.1273458) · [Author's PDF, revised in 2016](https://svr-sk818-web.cl.cam.ac.uk/keshav/papers/07/paper-reading.pdf).
- **S. Keshav and Yashar Ganjali (2026).** *How to Read a Paper Using AI*. Adapts the three passes to AI-assisted reading and includes a worked example in the appendix. [Manuscript PDF](https://svr-sk818-web.cl.cam.ac.uk/keshav/images/Reading_Paper_Using_AI.pdf#page=1).
- **S. Keshav (2026).** *How to Read a Paper Using AI*. The author's post introduces the method, gives an example and discusses its limitations. [Author's blog](https://svr-sk818-web.cl.cam.ac.uk/keshav/blog/posts/2026-12-04-how-to-read-a-paper-using-ai.html).

The [method notes](docs/method.md) map specific sections of these sources to the skill's marine science workflow.

## How it works

```mermaid
flowchart TD
    Intake["Paper or folder + reader's goal"] --> P1["1 · Converge"]
    P1 --> Direct["Orientation or screening"]
    P1 --> P2["2 · Focus"]
    P2 --> P3["3 · Diverge"]
    P1 --> Evidence["Selected PDF pages and figures"]
    P2 --> Evidence
    P3 --> Record["Cards, log, report and graphs"]
    Direct --> Record
    Record --> Library["Approved reading library"]
    Library --> P1
```

The first pass examines the article type, context, the strength of a specific assumption or recommendation, contribution and clarity. Suggested reading routes link a reader's question to a passage and to what that passage helps them understand or decide. During guided reading, the agent waits for the reader to inspect the passage or panel before asking a question. The third pass compares the reader's reconstruction with the source.

| Resource | Purpose |
| --- | --- |
| [SKILL.md](skills/read-marine-papers/SKILL.md) | Core workflow and evidence rules |
| [Domain guide](skills/read-marine-papers/references/domains.md) | Physical, biological, chemical and geological oceanography, with estuary and eddy examples |
| [Workflows](skills/read-marine-papers/references/workflows.md) | Individual papers, folders, reading cards, logs, reports and literature searches |
| [PDF tools](skills/read-marine-papers/references/pdf.md) | Inventory, page selection, figure rendering and crops |
| [Graphs](skills/read-marine-papers/references/graphs.md) | Within-paper and literature graphs with source locations and verification status |
| [Methods and sources](docs/method.md) | How the workflow adapts Keshav and Ganjali's reading methods |

```mermaid
flowchart TD
    Q["Scientific question"] --> C["Claim"]
    M["Method"] --> E["Evidence"]
    E --> C
    S["Assumption"] --> M
    L["Limitation"] --> C
```

For literature graphs, each edge records whether one paper cites, extends or has a provisional relationship to another. The JSON retains source locations. The local script checks the graph structure and can export Mermaid, DOT or JSON.

## Agent setup

Copy `read-marine-papers/` into the destination directory.

| Agent | Project or personal destination | Invoke |
| --- | --- | --- |
| [Codex](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) | `.agents/skills/` or `~/.agents/skills/` | `$read-marine-papers` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/` or `~/.claude/skills/` | `/read-marine-papers` |
| [Antigravity CLI](https://antigravity.google/docs/skills/) | `.agents/skills/` or `~/.gemini/antigravity-cli/skills/` | `/read-marine-papers` |
| [OpenCode](https://opencode.ai/docs/skills) | `.opencode/skills/` or `~/.config/opencode/skills/` | `@read-marine-papers` |
| [Hermes Agent](https://hermes-agent.nousresearch.com/docs/user-guide/features/skills) | `.hermes/skills/` in a trusted project or `~/.hermes/skills/` | `/read-marine-papers` |
| [OpenClaw](https://docs.openclaw.ai/tools/skills) | `<workspace>/skills/` or `~/.openclaw/skills/` | `/skill read-marine-papers` |
| [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md) | `.dsh/skills/`, `.agents/skills/` or `~/.dsh/skills/` | `/read-marine-papers` with the preview harness's `tool-skill` |

Install from GitHub with the [skills CLI](https://github.com/vercel-labs/skills).

```sh
npx skills add sebacornnejo/ocean-paper-reader --skill read-marine-papers
```

If your agent supports direct file reading, you can also ask it to read [SKILL.md](skills/read-marine-papers/SKILL.md) and follow the linked references. The local helpers use Python 3.9 or later. PDF extraction and rendering use Poppler (`pdfinfo`, `pdftotext`, `pdftoppm`). Interactive tests across all seven agents are still pending.

## Language preferences

Specify the source language, the language for working notes, the language for interpreting your questions and the language for answers independently. Working notes default to the article's language, and Neutral Latin American Spanish is the default when the conversation does not indicate a language. The optional local detector samples up to two PDF pages and returns an estimate without returning article text. See the [language guide](skills/read-marine-papers/references/languages.md).

There are compact guides in [English](skills/read-marine-papers/references/locales/en.md), [French](skills/read-marine-papers/references/locales/fr.md), [Russian](skills/read-marine-papers/references/locales/ru.md), [Simplified Chinese](skills/read-marine-papers/references/locales/zh-Hans.md), [Vietnamese](skills/read-marine-papers/references/locales/vi.md) and [Hindi](skills/read-marine-papers/references/locales/hi.md). The [assisted Mapudungun mode](skills/read-marine-papers/references/locales/arn.md) accepts reader-provided glossaries and spelling preferences. Scientific terms and translations are still pending speaker review.

## Local tools in version 1.0.0

For a focused question, the agent can search for terms from the paper and open the candidate pages. For a folder, it can create an index and pending reading cards before scientific review begins. Both helpers run locally in Python. [Passage search](skills/read-marine-papers/references/passages.md) · [Batch cards](skills/read-marine-papers/references/cards.md).

The evaluation includes simulated readers, real papers, visual inspection and a reproducible context-size benchmark. [Reading trials](docs/reading-trials.md) · [Context benchmark](docs/context-benchmark.md).

## Verify the package

```sh
python3 -m unittest discover -s tests -v
```

The [review notes](docs/review.md) document the test scenarios, checks and remaining limitations.
