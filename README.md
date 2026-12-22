# Extracting Article-Level Legal Dependencies from Swiss Federal Law using LLMs

**Accepted at [SwissText 2026](https://www.swisstext.org/current/)** — (University of Zurich, 10 June 2026).
[![SwissText 2026](https://img.shields.io/badge/SwissText-2026-blue)](https://aclanthology.org/2026.swisstext-1.13/)
[![Paper](https://img.shields.io/badge/ACL_Anthology-Paper-b31b1b)](https://aclanthology.org/2026.swisstext-1.13.pdf)

## Overview
<p align="center">
  <img src="./swiss-law-branches.png"
       alt="Swiss Federal Law Article-Level Dependency Extraction Pipeline"
       width="100%">
</p>

This repository is the **official companion** to the paper: it implements the **deterministic citation-feature extraction** and **LLM-based assignment** stages of our **hybrid pipeline** for Swiss **SR** law on [Fedlex](https://www.fedlex.admin.ch/). See [Evaluation summary](#evaluation-summary) for scale and main empirical findings.

| | |
|--|--|
| **Paper** | *Extracting Article-Level Legal Dependencies from Swiss Federal Law using LLMs* |
| **Venue** | SwissText 2026|
| **Pipeline** | Fedlex SR XML → **split (ii)** citation JSON → **split (iii)** LLM article assignments (`query_gpt_api_parseFINAL.py`) |
| **Data splits** | Document JSON, Citation-candidates JSON, Dependency Assignment JSON (see [Three data splits](#three-data-splits-paper-aligned)) |
| **License / use** | Educational and research; respect Fedlex [terms of service](https://www.fedlex.admin.ch) and `robots.txt` (see [License](#license)) |

**Suggested reading order:** [Abstract](#abstract) → [Contributions](#contributions) → [Evaluation summary](#evaluation-summary) → [Quick start](#quick-start) → [Three data splits](#three-data-splits-paper-aligned) → [Background](#motivation-domain-and-context) → [Appendix A](#appendix-a-llm-input-generator-technical-reference).

---

## Abstract

Understanding dependencies between legal provisions is essential for analyzing statutory corpora; yet, such relationships are rarely available in machine-readable form. We present a hybrid pipeline for extracting article-level dependencies from Swiss federal legislation on Fedlex, combining deterministic XML preprocessing with large language model (LLM)–based semantic resolution. Additionally, we release three complementary data splits—document-level JSON, structured citation candidates, and LLM-based article assignments—to support downstream legal NLP research. We evaluate our approach on 2,103 SR documents, yielding over 63,000 citation instances. While LLMs are effective at resolving semantically complex references, we observe substantial limitations in structured output reliability: approximately 21% of generated items violate the expected schema, with most errors being unrecoverable. Our findings highlight a key challenge in applying LLMs to structured legal information extraction and provide a new resource for tasks such as legal knowledge graph construction, citation analysis, and benchmarking structured prediction in the legal domain.

---
## Evaluation summary

Results reported in the **SwissText 2026** paper (full tables and analysis in the PDF):

| Metric | Result |
|---|---:|
| SR documents processed | 2,103 |
| Citation candidates extracted | 63,821 |
| Structurally valid assignments | 50,240 (78.72%) |
| Schema violations | 13,581 (21.28%) |
| Recoverable violations | 1,624 (11.96% of violations) |
| Unrecoverable violations | 11,957 (88.04% of violations) |
---

## Contributions

### 1. Hybrid deterministic–LLM extraction framework

Developed an end-to-end pipeline for constructing article-level dependency networks from Swiss federal legislation, combining deterministic XML parsing with LLM-based semantic reasoning.

- Automated legislative corpus acquisition through the Fedlex SPARQL endpoint.
- Implemented hierarchical XML parsing to preserve document structure, article identifiers and citation provenance.
- Developed deterministic context trimming to isolate relevant citation passages while reducing unnecessary LLM input.
- Leveraged GPT-5.1 to resolve semantically ambiguous references and associate cited provisions with their originating articles.

### 2. Structured citation feature extraction

Designed five complementary extraction mechanisms to capture explicit and implicit legal dependencies.

| Extraction mechanism | Purpose |
|---|---|
| Preamble callback | Map legislative acronyms to their corresponding statutes |
| SR link detection | Identify explicit cross-document legislative references |
| Local acronym resolution | Track statute abbreviations defined within individual articles |
| Preamble acronym resolution | Resolve implicit references inherited from the preamble |
| Article reference detection | Identify provision-level references within textual context |

### 3. Machine-readable legal NLP resources

Produced three complementary JSON datasets spanning **2,103 legislative documents** and **63,821 citation candidates**.

| Dataset | Content | Downstream application |
|---|---|---|
| Document-level JSON | Article text, metadata and legislative hierarchy | Legal retrieval and corpus analysis |
| Citation-candidate JSON | Extracted references, contextual snippets and source identifiers | Semantic resolution and LLM fine-tuning |
| Article-assignment JSON | Predicted dependencies, confidence and reasoning | Legal knowledge graphs and dependency analysis |

### 4. Empirical analysis of LLM reliability

Conducted large-scale structural evaluation and targeted manual verification to characterize the capabilities and limitations of LLM-based legal information extraction.

- Established an edge-case validation set covering diverse legal citation patterns.
- Quantified schema compliance, end-to-end structural coverage and post-processing recoverability.
- Identified source-article attribution as the dominant structural failure mode, motivating subsequent research into constrained generation and supervised fine-tuning.
---

## Citation

If you use this code or build on our method, please cite the SwissText 2026 paper:

```bibtex
@inproceedings{swisstext2026-swiss-legal-article-deps,
  title     = {Extracting Article-Level Legal Dependencies from Swiss Federal Law using LLMs},
  author    = {Cho, Steven and Kiepura, Anna},
  booktitle = {Proceedings of the 11th Swiss Text Analytics Conference (SwissText 2026)},
  year      = {2026},
  address   = {Zurich, Switzerland},
  publisher = {Association for Computational Linguistics}
}
```

---

## Acknowledgments

This thesis work was carried out in collaboration with the **Institute of Neural Informatics (INI)** at the **University of Zurich (UZH)** and the **Department of Information Technology and Electrical Engineering (ITET)** at **ETH Zurich**.

---

## Motivation, domain, and context

### Why provision-level dependencies matter

Understanding **relationships between legal provisions** is central to a coherent view of statute law. Legal texts **cite other statutes and articles**, forming a dense **dependency network** across the corpus. Recovering these links supports **legal retrieval**, **impact analysis** when norms change, and **legal knowledge graph** construction. The difficulty is that citations appear in **many linguistic forms** and are **not given as a machine-readable graph** in the source publications.

### Fedlex, SR, and the machine-readability gap

In Switzerland, federal legislation is published on **[Fedlex](https://www.fedlex.admin.ch/)**, including the **Systematische Rechtssammlung (SR)**. Texts are available as **AkomaNtoso XML**, but **article-level cross-references are not explicitly encoded** as structured edges: they must be **reconstructed** from **running text**, **footnotes** (`authorialNote`), and **hyperlinks**. This repository targets that gap with a **hybrid** approach: **deterministic** parsing and candidate extraction, then **LLM-mediated** resolution to **article-level** targets.

### Landesrecht and browsing structure

For navigation context, Swiss federal material on Fedlex is organized in broad categories, then the **systematic collection**, including **Landesrecht** ([internal-law overview](https://www.fedlex.admin.ch/de/cc/internal-law/1)). The Landesrecht UI uses a **left** navigation (e.g. “Staat - Volk - Behörden”) and **right-hand** subsection listings; many pages link to **XML files** of the full instrument.

### How Swiss legal XML files are organized

Documents follow a consistent hierarchy:

1. **Titel** (title) — top-level unit  
2. **Kapitel** (chapter) — within a Titel  
3. **Article** — provisions within a Kapitel  
4. **Paragraph** — numbered subdivisions  
5. **Letters** — further subdivisions  

This regularity supports **deterministic** extraction of article bodies, metadata, and anchor points for citations.

### Resource and downstream use

The released **three JSON splits** (see below) are meant for **downstream legal NLP**: e.g. **citation analysis**, **graph construction**, and **benchmarking structured prediction**—including studies of **LLM reliability** when the target is a **strict JSON schema** rather than free text alone.

---

## Quick start

```bash
# Install dependencies
pip install -r requirements.txt

# Bulk-download SR XML into fedlex_scraped_SR_XMLfiles/ (requires aiohttp, tqdm)
python3 scrape_fedlex_xml.py

# Split (ii): citation candidates from one SR XML (path under fedlex_scraped_SR_XMLfiles/ or elsewhere)
python3 GPT_LLM_input_generator.py fedlex_scraped_SR_XMLfiles/SR-420.1-01072023-DE.xml

# Split (iii): LLM assignments (set OPENAI_API_KEY; optional: edit MAX_FILES in the script)
python3 query_gpt_api_parseFINAL.py
```

---

## Repository layout

| Path | Role |
|------|------|
| `scrape_fedlex_xml.py` | Async bulk download of SR **AkomaNtoso XML** via the Fedlex **SPARQL endpoint** (`fedlex.data.admin.ch`); writes one consolidation file per SR entry into `fedlex_scraped_SR_XMLfiles/` |
| `fedlex_scraped_SR_XMLfiles/` | **Downloaded SR XML corpus** (`SR-…-DE.xml`); primary input for `GPT_LLM_input_generator.py` and `compute_article_citation_stats.py` |
| `GPT_LLM_input_generator.py` | **Split (ii):** structured **citation candidates** (LLM-ready JSON) → `XML_SR_Extractedfeatures_for_LLMinput/` |
| `query_gpt_api_parseFINAL.py` | **Split (iii):** reads `XML_SR_Extractedfeatures_for_LLMinput/*.json`, calls the OpenAI API, writes `output_artikel_assignments/large_LLM_artikel_output_*.json` |
| `compute_article_citation_stats.py` | Batch metrics over `fedlex_scraped_SR_XMLfiles/` and paired `output_artikel_assignments/` JSON |
| `parser_prompt.txt` | Task spec bundled into `query_gpt_api_parseFINAL.py` prompts |
| `requirements.txt` | Python dependencies |
| `landesrecht_sections.json` | Static Landesrecht section id → title map (reference data) |
| `main_section.json` | Main section mappings (reference data) |
| `XML_SR_Extractedfeatures_for_LLMinput/` | **Split (ii) corpus:** `GPT_Large_LLM_input_<SR-stem>.json`; see [below](#xml_sr_extractedfeatures_for_llminput-split-ii) |
| `output_artikel_assignments/` | **Split (iii)** outputs: `large_LLM_artikel_output_*.json` |

### Scripts and folders (data flow)

End-to-end relationships (inputs → script → output location):

1. **`scrape_fedlex_xml.py`** → **`fedlex_scraped_SR_XMLfiles/`** — SR AkomaNtoso XML via Fedlex SPARQL (`aiohttp`).
2. **`fedlex_scraped_SR_XMLfiles/*.xml`** → **`GPT_LLM_input_generator.py`** → **`XML_SR_Extractedfeatures_for_LLMinput/GPT_Large_LLM_input_*.json`** — **split (ii)**.
3. **`XML_SR_Extractedfeatures_for_LLMinput/*.json`** → **`query_gpt_api_parseFINAL.py`** → **`output_artikel_assignments/large_LLM_artikel_output_*.json`** — **split (iii)** (requires `OPENAI_API_KEY`; see script constants).
4. **`compute_article_citation_stats.py`** — aggregates stats over **`fedlex_scraped_SR_XMLfiles/`** and matching **`output_artikel_assignments/`** files.

**Split (i)** (article-level *document JSON* from the paper) is **derived from the SR AkomaNtoso XML** (downloaded by `scrape_fedlex_xml.py` into `fedlex_scraped_SR_XMLfiles/`). This repository snapshot does **not** include the script that materializes split (i) JSON, but the raw XML inputs needed to produce it are present.

---

## Three data splits (paper-aligned)

The paper releases **three complementary JSON views** of the same underlying legislation:

| Split | Content | Typical artifacts in this repo |
|-------|---------|--------------------------------|
| **(i) Document-level JSON** | Article-granular text and metadata (titles, hierarchy, hyperlinks, `ref_articles` where extracted) | **Input XML available here:** `fedlex_scraped_SR_XMLfiles/` (from `scrape_fedlex_xml.py`). Split (i) JSON is generated from that XML (paper release / external generator; **not** included in this snapshot). |
| **(ii) Structured citation candidates** | Normalized items (SR links, preamble/local acronyms, `Art. …` refs) with paragraph context for LLM input | `GPT_LLM_input_generator.py` → `XML_SR_Extractedfeatures_for_LLMinput/GPT_Large_LLM_input_*.json` |
| **(iii) LLM-based article assignments** | Predicted links from **citing** article (or preamble) to **target** SR **articles**, with confidence / reasoning | `query_gpt_api_parseFINAL.py` → `output_artikel_assignments/large_LLM_artikel_output_*.json` |

Together they support **legal knowledge graph** edges, **citation** studies, and **structured extraction** benchmarks.

### Output JSON (field definitions)

**Explanations of variables and dictionary keys** for all three splits—**(i)** article-level document JSON, **(ii)** citation-candidate items (e.g. `item_type`, `SNIPPET`, `ARTICLE_EID`, `TARGET_SR`), and **(iii)** LLM assignment objects (e.g. `assigned_articles`, `confidence`, `reasoning`)—are given in the **SwissText 2026 paper** (data / schema subsection of the camera-ready version). This README states **which scripts and folders** produce each split; use the paper as the **normative** field reference. Example files: `XML_SR_Extractedfeatures_for_LLMinput/*.json`, `output_artikel_assignments/large_LLM_artikel_output_*.json`.

### XML_SR_Extractedfeatures_for_LLMinput (split ii)

This directory stores **structured citation candidates** produced **deterministically** from each SR **AkomaNtoso** XML file. It is **not** raw model output: `GPT_LLM_input_generator.py` walks the XML, detects SR links (including `href` / `fedlex:rs-uri`), preamble and in-text acronyms, and internal “Art. …” references, and emits one JSON file per instrument (`GPT_Large_LLM_input_<SR-stem>.json`). Each file is a list of typed items (`item_type`, `SNIPPET`, `ARTICLE_EID`, etc.) intended as **compact, model-ready input** for an LLM or API (e.g. `query_gpt_api_parseFINAL.py`) to resolve **which target articles** are implied when the source text cites another SR only at instrument level. Field definitions: **paper** ([above](#output-json-field-definitions)). Extraction logic: [Appendix A](#appendix-a-llm-input-generator-technical-reference). Split (iii) prompting: **`parser_prompt.txt`** (loaded by `query_gpt_api_parseFINAL.py`) and the **paper**.

---

## Features overview

**Hybrid pipeline (paper):** **deterministic** feature extraction for **split (ii)**, then **LLM** resolution for **split (iii)**. This repository implements **SPARQL bulk download**, **`GPT_LLM_input_generator.py`**, and **`query_gpt_api_parseFINAL.py`**; **split (i)** is described for completeness but is **out of scope** for the scripts here.

### SR XML bulk download (`scrape_fedlex_xml.py`)

Async downloads current SR consolidations as AkomaNtoso XML into **`fedlex_scraped_SR_XMLfiles/`** via `fedlex.data.admin.ch` SPARQL (`aiohttp`, `tqdm`).

### LLM input generator (`GPT_LLM_input_generator.py`) — split (ii)

Builds **structured citation candidates**: **context windows** around SR references, acronyms, and internal “Art. …” mentions so an LLM can resolve **which target articles** are intended when the source cites only an SR number or shorthand.  

**Addresses:** semantic ambiguity (instrument vs article), acronym chains, internal vs external references, implicit citations.  

**Implementation detail:** SR link detection (`href` / `fedlex:rs-uri`), five `item_type` channels, leaf-only text extraction — [Appendix A](#appendix-a-llm-input-generator-technical-reference).

### LLM article assignment client (`query_gpt_api_parseFINAL.py`) — split (iii)

Loads **`parser_prompt.txt`** and project **README** as context, sends each **`GPT_Large_LLM_input_*.json`** to the OpenAI Chat Completions API, and writes **`large_LLM_artikel_output_*.json`** under **`output_artikel_assignments/`**. Configure **`MODEL_NAME`**, **`MAX_FILES`**, and API key (`OPENAI_API_KEY`) in the script.

### Batch statistics (`compute_article_citation_stats.py`)

Pairs XML under **`fedlex_scraped_SR_XMLfiles/`** with assignment JSON in **`output_artikel_assignments/`** for aggregate citation / article counts.

---

## Expected Landesrecht sections

1. **Staat - Volk - Behörden** (State - People - Authorities)  
2. **Privatrecht - Zivilrechtspflege - Vollstreckung** (Private Law - Civil Justice - Enforcement)  
3. **Strafrecht - Strafrechtspflege - Strafvollzug** (Criminal Law - Criminal Justice - Execution)  
4. **Schule - Wissenschaft - Kultur** (School - Science - Culture)  
5. **Landesverteidigung** (National Defense)  
6. **Finanzen** (Finances)  
7. **Öffentliche Werke - Energie - Verkehr** (Public Works - Energy - Transport)  
8. **Gesundheit - Arbeit - Soziale Sicherheit** (Health - Labor - Social Security)  
9. **Wirtschaft - Technische Zusammenarbeit** (Economy - Technical Cooperation)  

---

## Requirements and installation

- Python 3.7+  
- `xml.etree.ElementTree` (stdlib)  
- `requests`, `beautifulsoup4`, `lxml`  

```bash
pip install -r requirements.txt
```

---

## Usage examples

### Split (ii): citation JSON from SR XML

```bash
python3 GPT_LLM_input_generator.py fedlex_scraped_SR_XMLfiles/SR-611.01-01012026-DE.xml
# → XML_SR_Extractedfeatures_for_LLMinput/GPT_Large_LLM_input_SR-611.01-01012026-DE.json
```

For manual LLM runs (without the API script), use **`parser_prompt.txt`** together with the **paper**’s field definitions for split (iii).

### Split (iii): OpenAI batch client

```bash
export OPENAI_API_KEY=...
python3 query_gpt_api_parseFINAL.py
# → output_artikel_assignments/large_LLM_artikel_output_<SR-stem>.json
```

---


### Key findings

- **Semantic resolution:** Following iterative refinement, the pipeline correctly resolved all extracted dependencies across 30 manually verified documents covering every identified citation edge-case category.
- **Structured output reliability:** 21.28% of generated assignments violated the expected JSON schema.
- **Failure analysis:** 99.68% of unrecoverable violations involved a missing `ARTICLE_EID`, preventing reliable association between a citation and its originating article.

These findings motivate schema-constrained generation and supervised fine-tuning to improve structured output reliability.

> Manual verification was limited to 30 selected documents. The 78.72% corpus-wide coverage measures structural validity, not semantic accuracy.

See [Section 5 of the published paper](https://aclanthology.org/2026.swisstext-1.13.pdf#page=4) for the complete evaluation.

## Implementation status (this repo)

- **`scrape_fedlex_xml.py`:** Fedlex SPARQL → **`fedlex_scraped_SR_XMLfiles/`**  
- **`GPT_LLM_input_generator.py`:** SR XML → **split (ii)** → **`XML_SR_Extractedfeatures_for_LLMinput/`**  
- **`query_gpt_api_parseFINAL.py`:** split (ii) JSON → OpenAI → **split (iii)** → **`output_artikel_assignments/`**  
- **`compute_article_citation_stats.py`:** batch stats over XML + assignment pairs  
- **Split (i)** tooling not included in this snapshot (paper data / external parsers)  

---




## Future extensions

Beyond the paper’s released splits and evaluation:

1. Optional HTML navigation scraping (subsections) in addition to SPARQL XML harvest  
2. Full structural tree export: Titel → Kapitel → Article → Paragraph  
3. Consolidated SR-wide database and versioning aligned with Fedlex updates  
4. Constrained decoding / grammar-based generation to **reduce the ~21% schema violation rate**  
5. Temporal **change detection** and impact analysis using recovered dependency edges  

---

## License

Educational and research use. Respect [fedlex.admin.ch](https://www.fedlex.admin.ch) **terms of service** and **robots.txt**.

---

## Appendix A: LLM input generator (technical reference)

This appendix preserves the full design of `GPT_LLM_input_generator.py`: how SR links are found, how text is scoped, and what each `item_type` means.

### Motivation (citation ambiguity)

Swiss texts often cite **whole SR numbers** without listing articles. Resolving “which articles” needs:

- **Semantic ambiguity** (document-level vs article-level)  
- **Acronym resolution** (FHG → which SR)  
- **Same vs other document**  
- **Implicit** references via preamble or local definitions  

The generator emits **snippets and metadata** so an LLM (or downstream rules) can disambiguate.

### Robustness: SR link detection

Swiss XML may put the norm URL in **`href`** or **`fedlex:rs-uri`** (with `href` sometimes pointing at taxonomy).

- **Pattern:** `/eli/cc/` identifies consolidated law URLs.  
- **Protocol/domain:** tolerant of `http`/`https` and host variants.  
- **`fedlex:rs-uri` access:** tries `{http://fedlex.admin.ch/}rs-uri`, bare `fedlex:rs-uri`, and scanning attributes for `rs-uri`.  

**Why both attributes:** some `<ref>` elements use `href` for classification and `fedlex:rs-uri` for the actual SR ELI link.  

**Duplicates:** if both attributes carry distinct `eli/cc` links, both are kept; deduplication uses SNIPPET and `ARTICLE_EID` where appropriate.

**Example patterns:**

```xml
<!-- SR in href -->
<ref href="https://fedlex.data.admin.ch/eli/cc/2016/227">SR 611.0</ref>

<!-- SR in fedlex:rs-uri, taxonomy in href -->
<ref 
  fedlex:rs-uri="https://fedlex.data.admin.ch/eli/cc/2016/712"
  href="https://fedlex.data.admin.ch/vocabulary/legal-taxonomy/6877">
  SR 420.2
</ref>
```

### Detection methodologies

#### 1. Preamble callback (`preamble_callback`)

**Purpose:** Dictionary of preamble acronyms → SR links.

**Method:** Find single-word acronyms in parentheses (e.g. `(FHG)`), skip those inside `authorialNote`, pair with nearest `authorialNote` that contains an `eli/cc` ref; emit one summary item.

**Why:** Document-wide shorthand (“FHG”) should map to SR 611.0 everywhere without re-deriving per mention.

**Edge cases:** `.tail` text; multiple nearby SR links; duplicate acronym defs (first wins).

#### 2. SR link detection (`SR_link_detection`)

**Purpose:** Standard footnote-style SR cites with **full paragraph** context.

**Method:** All `authorialNote` nodes; refs whose `href` starts with `https://fedlex.data.admin.ch/eli/cc`; walk parents for article vs preamble; paragraph from `<content>` / `<p>`; strip other `authorialNote` text in that paragraph but keep the current note text.

**Why:** Paragraph context explains *why* the cite appears.

**Edge cases:** preamble → `ARTICLE_EID: "preamble"`; multiple refs in one paragraph; nested `<content>`.

#### 3. SR link with local acronym (`SR_link_with_local_acronym`)

**Purpose:** Acronym **defined in an article** (not preamble) and later uses.

**Method:** ALL-CAPS token before `authorialNote`; optional parens; scan forward in that article in **leaf** content nodes for mentions.

**Why:** Article-local defs (e.g. “DTI” in Art. 18) constrain interpretation.

**Edge cases:** `I/O`, `A-B`; leaf-only extraction; titles excluded.

#### 4. Preamble acronym in body (`preamble_acronym`)

**Purpose:** Body text uses a **preamble** acronym → implicit cite to that SR.

**Method:** Use preamble map; scan article text (not `authorialNote`); merge contexts per article+acronym with `...`.

**Why:** “… gemäss FHG …” in Art. 27 implies SR 611.0 without a fresh footnote.

**Edge cases:** multiple mentions in one article (one item); subheadings/lists; avoid duplicating explicit footnote items.

#### 5. Artikel references (`artikel_reference`)

**Purpose:** Internal “Art. …” / “Artikel …” cross-refs (same or related act).

**Method:** Regex in **leaf** nodes under `<content>` only; dedupe vs other methods.

**Why:** Links provisions (“see Art. 27b”) for assignment and graph logic.

**Edge cases:** 27a/27b; ranges like Art. 13–18; parent/child duplication.

### Leaf-level element strategy

To avoid counting the same string in nested wrappers, extraction uses leaves only:

- `<p>`, `<item>`, `<listIntroduction>`, `<subheading>`

So a phrase nested as `content > item > p` is taken once from `<p>`.

### JSON keys (split ii)

**Normative definitions** of each key and `item_type` variant appear in the **paper**. The generator follows the detection rules above; inspect emitted files under `XML_SR_Extractedfeatures_for_LLMinput/` for concrete instances.
