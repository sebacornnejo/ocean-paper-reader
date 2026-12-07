# Read marine science papers

[Español](README.md#espanol) · **English** · [Original sources](#original-sources)

<img src="skills/read-marine-papers/assets/icon.png" width="112" alt="Open notebook with an ocean eddy" />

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
