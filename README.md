# Auto-sentiment-copilot-V1

Auto-sentiment-copilot-V1 is a research prototype for transforming heterogeneous crowd feedback into inspectable requirement signals for smart connected products.

This project is not only a sentiment analysis dashboard. Its research focus is platform-aware requirement signal extraction:

```text
source platform → topic cluster → evidence sample → requirement signal
```

This repository is the primary code artifact for the CrowdRE 2026 paper:

> Beyond App Reviews: Mining Crowd Feedback for Smart Connected Product Requirements  
> CrowdRE 2026 Workshop @ IEEE RE'26  
> Author: Zhimin Wang, Shanghai Jiao Tong University  
> Status: Under review

## Project Information

| Item | Description |
|---|---|
| Status | Research prototype / Paper artifact |
| Repository | https://github.com/MyraWang0406/Auto-sentiment-copilot-V1 |
| Live Demo | https://global-auto-sentiment.myrawzm0406.online/ |
| Research Area | Crowd-Based Requirements Engineering, Smart Connected Products, Human-AI Collaboration |
| Main Methods | Cross-platform crawling, sentiment analysis, topic tagging, evidence clustering, requirement signal extraction |
| Intended Use | Research demonstration and paper artifact, not production deployment |

## Research Motivation

CrowdRE has spent its first decade primarily mining app store reviews. However, smart connected products generate feedback across many different platforms, including Reddit, Bilibili, GSMArena, Notebookcheck, SMZDM, and domain-specific communities.

These platforms do not produce the same kind of requirement evidence.

A Reddit discussion, a Bilibili comment, a GSMArena review, and a second-hand vehicle complaint may all describe the same product, but they surface different concerns, user groups, and requirement vocabularies.

This project studies how platform identity shapes what requirements become visible.

## Research Questions

RQ1. How can heterogeneous crowd feedback be transformed into inspectable requirement signals for smart connected products?

RQ2. How does platform identity shape the requirement vocabulary observed in user-generated feedback?

RQ3. How can requirement candidates preserve traceability back to source platform, topic cluster, and evidence sample?

## What This Repository Is

This repository is the main code and system artifact for the CrowdRE-related prototype.

It includes:

- crawler scripts
- platform adapters
- domain-specific product configurations
- NLP processing logic
- sentiment and topic analysis modules
- backend analysis interface
- frontend prototype
- aggregate analysis outputs

Paper files, LaTeX source, submission history, and archived analysis outputs are stored separately in:

```text
CrowdRE2026-Beyond-App-Reviews-Archive
```

## Product Domains Covered

| Domain | Description |
|---|---|
| Smartphones | Feedback from Reddit, Bilibili, GSMArena / Notebookcheck, and SMZDM |
| Smart vehicles | New-energy vehicles and traditional premium vehicle brands |
| Robot vacuums | Premium all-in-one and value-segment products |
| Smart home | Expansion area, still in progress |

## Paper Connection: Code to Paper Mapping

| Paper Component | What It Does | Where in This Repository |
|---|---|---|
| Stage 1: Data Collection | Crawlers for Reddit, Bilibili, GSMArena, SMZDM | `crawlers/`, `phones/`, `cars/` |
| Stage 2: Filtering and Labeling | Noise filtering, sentiment labeling, Chinese / English text processing | NLP modules under domain folders |
| Stage 3: Requirement Signals | Topic tagging, complaint flagging, evidence clustering | `backend/` analysis logic |
| Stage 4: LLM Interface | Evidence-backed analyst query interface | `backend/main.py` |
| Vehicle Subproject | Smart vehicle corpus from Bilibili and Reddit | `cars/` and `UsedCarInsightForManus` |

## Corpus Summary

| Platform | Domain | Language | Size | Role in Analysis |
|---|---|---|---:|---|
| Reddit | Smartphone | English | 3,569 | Formal |
| Bilibili | Smartphone | Chinese | 941 | Formal |
| GSMArena / Notebookcheck | Smartphone | English | 460 | Formal |
| SMZDM | Smartphone | Chinese | 14 | Exploratory only |
| Bilibili | Smart vehicle | Chinese | 16,334 comments | Formal |
| Reddit | Smart vehicle | English | 1,715 comments | Formal |

## Key Design Decisions

### Platform as a variable, not a source label

The first pipeline iteration merged all platforms before analysis. Reddit volume dominated the smartphone corpus, suppressing Bilibili’s price-value signal and GSMArena’s update-cadence vocabulary.

The revised pipeline stratifies by platform first. Platform differences are treated as structural signals rather than incidental noise.

### Noise as a platform property

Bilibili vehicle comments contain short, off-topic, or emoji-only comments. This is not merely a data quality problem. It reflects platform culture and interaction style.

The pipeline therefore treats noise as a platform-specific property that must be inspected before topic and requirement-signal analysis.

### Evidence-to-requirement signal, not sentiment-to-dashboard

The pipeline does not stop at sentiment scores.

Each requirement candidate should link back to:

- source platform
- topic cluster
- evidence count
- inspectable sample text

## System Overview

```text
platform data collection
→ text cleaning and filtering
→ sentiment / topic / complaint tagging
→ platform-stratified analysis
→ evidence clustering
→ requirement signal extraction
→ analyst-facing interface
```

## Repository Structure

```text
Auto-sentiment-copilot-V1/
├── phones/              # Smartphone corpus and processing modules
├── cars/                # Smart vehicle corpus, configurations, crawlers, and data
├── robots/              # Robot vacuum configurations and crawlers
├── smart_home/          # Smart home product expansion area
├── backend/             # Unified backend API and analysis interface
├── frontend/            # Multi-product frontend interface
├── crawlers/            # Shared crawler utilities
└── README.md
```

## Smart Vehicle Configuration

The vehicle module covers both new-energy brands and traditional premium brands.

Examples include:

| Category | Example Brands / Models |
|---|---|
| New-energy brands | Tesla, Leapmotor, Neta, Zeekr, AION, ARCFOX, IM Motors |
| Traditional / premium brands | BYD, BMW, Mercedes-Benz, Audi, Toyota, Volkswagen, GM |
| Huawei-related brands | AITO Wenjie, Zhijie |

The vehicle corpus is used to study requirement signals around battery health, OTA reliability, maintenance, dealer trust, platform trust, and second-hand transaction transparency.

## Robot Vacuum Configuration

The robot vacuum module includes:

| Category | Example Brands |
|---|---|
| Premium all-in-one | Roborock, Dreame, Ecovacs, Narwal, iRobot |
| Value segment | Xiaomi / Mijia, 360, Tineco, Bissell |

This module is currently an expansion area and is less central than the smartphone and vehicle analysis.

## Quick Start

Install dependencies:

```bash
pip install -r requirements.txt
```

Run crawler examples:

```bash
cd cars/crawlers
python crawl_cars.py
```

```bash
cd robots/crawlers
python crawl_robots.py
```

```bash
cd phones/crawlers
python standalone_crawl_reddit.py
```

Start backend:

```bash
cd backend
python main.py
```

Open frontend:

```text
frontend/index.html
```

## Data Notes

Raw comment text is not fully released in this repository.

Available materials include:

- crawler scripts
- keyword configurations
- platform adapters
- NLP processing logic
- sentiment and topic processing modules
- complaint flagging logic
- aggregate analysis outputs
- paraphrased sanity-check examples where appropriate

The repository is intended to support research traceability while avoiding unnecessary redistribution of raw platform data.

## Related Repositories

| Repository | Role |
|---|---|
| `Auto-sentiment-copilot-V1` | Primary code artifact and multi-domain entry point |
| `phone-sentiment-copilot-V1.1` | Smartphone crawler and platform-specific collection logic |
| `UsedCarInsightForManus` | Vehicle NLP pipeline, complaint extraction, and requirement candidate generation |
| `CrowdRE2026-Beyond-App-Reviews-Archive` | Paper PDF, LaTeX source, figures, analysis outputs, and submission history |

## Relation to Other Prototypes

This project is part of my broader research portfolio on traceable AI-assisted decision-making.

- `Auto-sentiment-copilot-V1` focuses on crowd feedback as requirement evidence.
- `UserResearchAgent-CF` focuses on decision memory and falsification recall after requirements decisions.
- `MatrixMirix.WhatIf` focuses on reflective decision-making before a decision is finalized.
- `ADX-Mirix-1.15-cursor` applies traceability to automated advertising decision workflows.

## Research Contribution

The contribution of this prototype is not a general-purpose sentiment dashboard.

It explores how crowd feedback can be transformed into requirement intelligence while preserving the evidence chain:

```text
platform
→ topic
→ evidence
→ requirement candidate
```

The research value lies in treating platform identity as a meaningful part of the requirement signal rather than as a disposable metadata field.

## Current Limitations

- Some topic and sentiment labels are exploratory NLP artifacts.
- The corpus is not benchmark-quality annotated data.
- Raw platform data is not fully released.
- Platform-specific sampling bias remains a major limitation.
- Requirement candidates require human inspection before use in real product decisions.
- Smart home and robot vacuum modules are less mature than the smartphone and vehicle modules.

## Citation

```text
Zhimin Wang.
"Beyond App Reviews: Mining Crowd Feedback for Smart Connected Product Requirements:
A Platform-Aware Experience Report Toward CrowdRE 2030."
CrowdRE 2026 Workshop @ IEEE RE'26, 2026. Under review.
```

## Research Fit

`CrowdRE` · `requirements engineering` · `smart connected products` · `crowd feedback mining` · `platform-aware analysis` · `human-AI collaboration`

## Status and Scope

This repository is a research artifact. It is intended to demonstrate data collection, processing logic, platform-aware analysis, and evidence-to-requirement-signal workflow.

It is not a production sentiment monitoring system.

## License

This repository is for research and portfolio demonstration purposes. Raw platform data is not fully redistributed.
