# Diagram tags

Every diagram on the site comes from a tag in the case study Google Doc. This page lists every board in `boards/`, grouped by the doc section it belongs to, with a tag ready to copy.

## How to write a tag

Put the tag in the doc as a paragraph of its own. Copy it from the rendered preview, so the line holds only the tag.

| Tag | Result |
|---|---|
| `[DIAGRAM: Board-name]` | The board, with its own caption |
| `[DIAGRAM: Board-name \| Your caption]` | The board, with this caption instead |
| `[DIAGRAM: Board-name \| wide]` | The board, wider than the text column |
| `[DIAGRAM: Board-name \| wide \| Your caption]` | Both options together |
| `[DIAGRAM: TODO what it should show]` | A dashed placeholder |

- Board names match whatever the capitals. A misspelled name gives a placeholder, and the import report lists it.
- Don't number figures. The site numbers them in order.
- The site ignores images in the doc, so GIFs can stay for people reading the doc.
- Only tagged diagrams appear. A board without a tag stays off the site, and the report lists it under "Boards not used".

## Boards by section

"Used" means the board was tagged in the doc's Draft 2 tab on 2026-12-18. The doc is the authority on where each board goes; this list only collects the names.

### 1. Introduction

| Tag | Shows | Used |
|---|---|---|
| `[DIAGRAM: Intro-example]` | The made-up visit used through the case study | Yes |

### 2. The problem domain

| Tag | Shows | Used |
|---|---|---|
| `[DIAGRAM: Problem-scores]` | Paired scores | Yes |
| `[DIAGRAM: Problem-variants]` | Enumerate-then-check variants | Yes |

### 3. Existing solutions

| Tag | Shows | Used |
|---|---|---|
| `[DIAGRAM: Existing-overview]` | Existing solutions overview | Yes |
| `[DIAGRAM: Existing-omissions]` | Omission results | Yes |
| `[DIAGRAM: Existing-commissions]` | Commission results | Yes |
| `[DIAGRAM: Existing-tradeoff]` | Accuracy against time | Yes |

The doc's comparison table in this section shows the same numbers as these three boards, so the site leaves it out. To keep it, see `DROP_TABLES` in the importer.

### 4. Our solution: Groundline

| Tag | Shows | Used |
|---|---|---|
| `[DIAGRAM: Our-omission-steps]` | The omissions evaluator's steps | Yes |
| `[DIAGRAM: Our-commission-lanes]` | The commission evaluators | Yes |
| `[DIAGRAM: Our-omission-results]` | Omission results with Groundline | Yes |
| `[DIAGRAM: Our-commission-results]` | Commission results with Groundline | Yes |
| `[DIAGRAM: Our-tradeoff]` | Accuracy against time with Groundline | Yes |
| `[DIAGRAM: Our-result-card]` | An example result | Yes |
| `[DIAGRAM: Our-integration-table]` | Ways to use Groundline | No |

### 5. Solution design

These boards are on the artifact's "Solution design" page. Their names start with `Research-`, and all four are wider than the text column.

| Tag | Shows | Used |
|---|---|---|
| `[DIAGRAM: Research-how-we-tested \| wide]` | How we tested | Yes |
| `[DIAGRAM: Research-many-calls-vs-one \| wide]` | Many model calls against one | Yes |
| `[DIAGRAM: Research-evaluator-comparison \| wide]` | Our steps beside Composo's | Yes |
| `[DIAGRAM: Research-one-fact-journey \| wide]` | One fact through the omissions evaluator | No |

`Research-one-fact-journey` covers the same ground as the site's step strip and fact card, so we may use only one of them. It might also fit section 4.

The step strip needs the five step headings in 5.3: Extract, Rank, Check, Refute, and Score and Flag. Before renaming one, tell whoever maintains `js/pipeline.js`. The import report warns when one has gone.

### 6. Integrations Architecture

| Tag | Shows | Used |
|---|---|---|
| `[DIAGRAM: Integrations-library]` | Groundline as a Python library | Yes |
| `[DIAGRAM: Integrations-self-hosted]` | The self-hosted service | Yes |
| `[DIAGRAM: Decisions-aws-up]` | `make aws-up`, step by step | Yes |
| `[DIAGRAM: Integrations-deepeval]` | Groundline's checks as DeepEval metrics | Yes |

### 7. Engineering decisions and trade-offs

| Tag | Shows | Used |
|---|---|---|
| `[DIAGRAM: Decisions-phone-line]` | The model client beside the pipeline | Yes |
| `[DIAGRAM: TODO Observability: your model client sends each call through your LLM gateway and records it in your monitoring]` | No board yet | No |
| `[DIAGRAM: Decisions-adapter-swap \| wide]` | Swapping the eval tool in the adapter | Yes |
| `[DIAGRAM: Decisions-rps-pifcr]` | RPS against PIFCR | Yes |
| `[DIAGRAM: Decisions-tier-table \| wide]` | Traffic by customer tier | No |
| `[DIAGRAM: Decisions-caddy-ec2]` | Caddy on EC2 | Yes |
