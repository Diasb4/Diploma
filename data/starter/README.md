# MAS starter data

Collected on 12 December 2026. Each JSON Lines file is UTF-8 with one record per line. The accompanying [manifest](manifest.json) records field names, the exact request or archive, selection rules, byte counts, SHA-256 checksums and source-specific reuse terms.

## AITU article metadata

The [OpenAlex API](https://help.openalex.org/api/) returned 944 articles for [Astana IT University](https://ror.org/05jnvbc31) for 2022–2025. The 50 most recent records all fall in December 2025. The sample contains work identifiers, titles, dates, topic and language metadata and the institution identifier. It excludes author lists and abstracts. Two records lack a DOI. Retain the OpenAlex work ID as the key.

The API metadata is available under [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). This file provides an import fixture for academic text. Its titles span the university. They establish neither current faculty membership nor supervision eligibility, interest or availability.

## Aligned translations

The [FLORES-101 release](https://github.com/facebookresearch/flores/blob/main/previous_releases/flores101/README.md) supplies the devtest split. We selected 120 of 1,012 aligned rows at equally spaced indices, preserved the original English, Russian and Kazakh texts and joined the source metadata by line number. We converted the subset to JSON Lines. Source article URLs remain in each row.

Credit goes to Goyal et al. (2022), [The Flores-101 Evaluation Benchmark for Low-Resource and Multilingual Machine Translation](https://doi.org/10.1162/tacl_a_00474), and the original contributors. The FLORES subset is distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Preserve credit, indicate changes and apply the same license when sharing adaptations of this subset.

## Repeating the language check

Use the MAS repository with its project dependencies installed. From the repository root run `python -m experiments.starter_retrieval`. The script checks both hashes and schemas before using the project’s own text preprocessing. It makes no network calls.

Each query has 120 target candidates. The expected target shares its original line number. Only a unique, positive maximum for that target counts as a hit.

| Direction | Hits | Positive aligned score | Queries with all scores zero |
|---|---:|---:|---:|
| English to Russian | 24 | 27 | 84 |
| English to Kazakh | 26 | 29 | 82 |
| Russian to Kazakh | 43 | 45 | 69 |

The columns overlap. This is a diagnostic of word overlap on translations. Measuring supervision relevance requires independently judged academic pairs. Keep any future restricted student records separate from these public files.
