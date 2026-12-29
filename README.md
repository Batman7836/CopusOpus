# pdf-parallel-aligner

A modular, resumable Python CLI pipeline that takes two raw book PDFs (an English source PDF and a Persian translation PDF) and produces a clean, sentence-segmented, parallel-aligned corpus (`TSV`, `JSONL`, and `TMX 1.4`) along with a quality-assurance report.

## Installation

```bash
pip install -e ".[dev]"
```

Optional ONNX CPU runtime for `wtpsplit`:

```bash
pip install -e ".[onnx]"
```

## Pipeline Stages

1. **Stage 1 (`extract.py`)**: Layout-aware `PyMuPDF` extraction & chapter splitting (`00_preface`, `01_chapter`, ..., `epilogue`) with `chapters_manifest.json` parity check.
2. **Stage 2 (`clean.py`)**: Language-specific EN/FA normalization, footnote stripping, verse collapsing, and Persian OCR cleanup.
3. **Stage 3 (`segment.py`)**: Neural sentence segmentation using `wtpsplit` (`sat-3l-sm` for EN, `sat-12l-sm` for FA) with abbreviation protection.
4. **Stage 4 (`align.py`)**: Chapter-level neural alignment using `sentence-transformers/LaBSE` and a many-to-many DP aligner (`1:1`–`1:4`, `4:1`, `2:2`, `1:0`/`0:1`).
5. **Stage 5 (`qa.py`, `refine.py`)**: Automated QA flagging + optional `--refine-with-llm` (OpenAI-compatible or Gemini via `LLM_API_KEY`).
6. **Stage 6 (`export.py`)**: Exports `corpus.tsv`, `corpus_clean.tsv`, per-chapter TSVs, `corpus.jsonl`, `corpus.tmx` (TMX 1.4), `flagged_for_review.tsv`, and `qa_report.md`.

## Usage

Run the full pipeline:

```bash
pdf-parallel-aligner --en-pdf en.pdf --fa-pdf fa.pdf --book-id life_of_greece
```

Run specific stages or chapters for fast iteration:

```bash
pdf-parallel-aligner --book-id life_of_greece --from-stage 2 --to-stage 6 --chapters 0,1,2
```

Run with optional LLM refinement for flagged spans:

```bash
set LLM_API_KEY=your_api_key
pdf-parallel-aligner --book-id life_of_greece --from-stage 5 --to-stage 6 --refine-with-llm
```

## Running Tests

```bash
pytest
```