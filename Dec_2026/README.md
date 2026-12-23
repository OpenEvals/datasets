# Polyglot Battlemode II

*Community-led multilingual LLM evaluation, December 2026*

[Polyglot Battlemode Part II](https://luma.com/c55n35pf) brought together community members to create prompts in their languages, compare two model responses, and evaluate response quality. This second public collection comprises **41 human A/B comparisons**, covering **82 model responses, 41 unique prompts, 5 languages, and 8 models**. Evaluations were submitted December 19–21, 2026 (UTC).

![Dataset overview: evaluations, model responses, unique prompts, and sessions](./polyglot-overview-blue.png)

## Language coverage

![Evaluations by language](./polyglot-languages-blue.png)

| Language | Comparisons |
|---|---:|
| Spanish | 19 |
| German | 13 |
| Hindi | 5 |
| Chinese | 3 |
| English | 1 |

Spanish and German represent **78%** of the collection. Language labels use the prompt metadata submitted by contributors.

## Task distribution

![Evaluations by task category](./polyglot-tasks-blue.png)

| Task category | Comparisons |
|---|---:|
| Culture & local context | 21 |
| Knowledge & explanations | 8 |
| Reasoning & problem-solving | 8 |
| Technical & coding | 2 |
| Advice & decision-making | 2 |

Culture and local context accounts for **51%** of comparisons. Tasks were submitted by community evaluators, rather than sampled from a fixed benchmark distribution.

## Human preferences

![Pairwise human preference distribution](./polyglot-preferences-blue.png)

Reviewers selected **A in 13 comparisons**, **B in 7**, **both good in 11**, and **both bad in 10**. Only **20 of 41 comparisons (49%)** selected a preferred response, versus 72% in the [November collection](../Nov_2026/README.md). The samples differ in task composition and contributors, so this change does not necessarily indicate a shift in model quality. A and B denote response positions, not fixed model identities.

## Criterion-level ratings

![Human evaluation criterion results](./polyglot-criteria-blue.png)

| Criterion | Yes | No | Unsure | Yes rate |
|---|---:|---:|---:|---:|
| Accuracy | 46 | 32 | 4 | **56.1%** |
| Usefulness | 50 | 26 | 6 | **61.0%** |
| Language naturalness | 74 | 5 | 3 | **90.2%** |
| Script accuracy | 30 | 3 | 5 | **78.9%** |

Ratings are per response: **82 observations** for accuracy, usefulness, and naturalness; **38 observations** for the optional script criterion. Yes rates are calculated from recorded ratings, including *Unsure* in the denominator.

In **7 of 20 decisive comparisons (35%)**, both responses had the same net *Yes minus No* score across the recorded criteria, indicating that pairwise preferences can capture distinctions not expressed by the individual binary ratings.

## Model comparisons

![Exploratory model win rates](./polyglot-models-blue.png)

| Model | Responses rated | Decisive wins | Win rate |
|---|---:|---:|---:|
| GPT-6.1 Sol | 4 | 2 / 2 | 100% |
| GPT-5 Mini | 12 | 5 / 6 | 83% |
| Kimi K2.5 | 14 | 5 / 8 | 63% |
| GPT-5 | 16 | 4 / 8 | 50% |
| DeepSeek V3.1 | 9 | 2 / 4 | 50% |
| DeepSeek V4 Flash | 18 | 2 / 8 | 25% |
| Mistral Large 3 | 5 | 0 / 3 | 0% |
| Grok 4.7 | 4 | 0 / 1 | 0% |

Win rates count wins among comparisons that selected A or B; *both good* and *both bad* are excluded. These figures are **exploratory, not a model leaderboard**: prompts, languages, opponents, and sample sizes vary by model. Results for models with only one or two decisive comparisons are especially uncertain.

## Evaluation method and limitations

- Each comparison consists of one prompt, two model responses, a pairwise preference, and response-level ratings for accuracy, usefulness, and language naturalness. Script accuracy is optional.
- Language and task classifications come from submission metadata in the CSV export. The display normalizes one nonstandard Spanish locale code (`sp-MX`) to `es-MX`, without modifying prompts or evaluations.
- This is a small, community-contributed, non-random sample. The descriptive results are useful for examining multilingual judgments and criterion-level differences, not establishing general model rankings.

## Community contributors

Thank you to **Claudia Flores-Saviaga, Santino Cervera, and Suzana Ilic**, and to everyone who contributed anonymously.
