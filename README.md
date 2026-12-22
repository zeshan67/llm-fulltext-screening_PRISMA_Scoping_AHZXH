# Local LLM full-text screening (Ollama + Docling)

A small pipeline that reads research papers (PDFs) and checks each one against the eight eligibility criteria (IC1 to IC8) of a scoping review on students' evaluative judgement in studio-based design education with generative AI. Everything runs on your own computer: no paper text is sent to any online service.

## What it does, in plain terms

1. **Convert.** Docling turns each PDF into plain text. The reference list is removed and the text is capped at 40,000 characters so it fits the model.
2. **Screen.** A local language model, served by Ollama, reads each text. For each criterion it says *met*, *failed* or *cannot tell* and quotes the passage it relied on. It then gives a decision: *include* (all met), *exclude* (any failed, coded E1 to E8 by the first failed criterion) or *unsure*.
3. **Check.** A script checks that every quote really appears in the paper. Models sometimes paraphrase and present the result as a quote. In testing this happened for about 1 in 6 quotes. A quote that cannot be found is flagged NOT FOUND for the reviewer to check.

**The model does not make final decisions.** It is a second reader that flags papers. The human reviewers decide, and the model's output is checked against their decisions. This follows the joint Cochrane, Campbell, JBI and CEE position that AI should not make final exclusions without validation and human oversight.

## What you need

- Windows 10/11, macOS or Linux.
- An NVIDIA GPU with 8 GB of memory is enough. It was tested on an RTX 4060 Ti 8 GB with 16 GB RAM. The pipeline also runs without a GPU, but much more slowly (minutes per paper instead of seconds).
- Python 3.10 or newer.
- [Ollama](https://ollama.com/download).

## Setup (once)

```powershell
# 1. Install Ollama (Windows; or download the installer from ollama.com)
winget install Ollama.Ollama

# 2. Download the model (about 5 GB). The 4b model (about 2.5 GB) is faster.
ollama pull qwen3:8b

# 3. Get this repository and install Docling
git clone <this repository's URL>
cd <repository folder>
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

The first conversion downloads Docling's layout models (a few hundred MB).

## Use

Put the PDFs in a folder called `pdfs`, named by record ID (for example `R0407.pdf`). Then:

```powershell
# 1. PDFs -> text (about 12 s per paper)
python screening/convert.py pdfs texts

# 2. Screen with the model (about 7 s per paper with qwen3:4b, about 27 s with qwen3:8b)
python screening/screen.py texts qwen3:8b results/qwen3_8b.jsonl

# 3. Check the quotes and make a table for the reviewers
python screening/check_quotes.py results/qwen3_8b.jsonl texts results/qwen3_8b_review.csv
```

Open the CSV in Excel. Each row is one paper and shows the model's decision and code, plus each criterion's status, quote and quote check.

All three steps can be stopped and run again: papers already done are skipped.

## Files

| File | What it is |
|---|---|
| `screening/prompt.py` | The frozen instructions given to the model (criteria IC1 to IC8) and the required answer format. Do not edit it once the prompt is frozen. |
| `screening/convert.py` | PDF to text with Docling (OCR off) |
| `screening/screen.py` | Sends each text to Ollama and saves the answers, one JSON line per paper |
| `screening/check_quotes.py` | Checks every quote against the text and writes the review CSV |

`pdfs/`, `texts/` and `results/` are kept out of the repository (`.gitignore`): papers are copyrighted, and results belong in the review's own records.

## Reproducibility

- Settings are fixed: temperature 0, seed 42, 16,384-token context, thinking off.
- Each output line records the model name and Ollama's digest for that exact model build, so a report can name the precise version.
- In testing, qwen3:8b gave identical output for all 10 Docling-converted papers across two runs.
- To report the method, give: the model name and digest, the Ollama version (`ollama --version`), the Docling version (`pip show docling`) and this repository's commit.

## Test results (16 Dec 2026, 10 papers)

| | GROBID | Docling |
|---|---|---|
| Median seconds per PDF | 30.9 | 12.2 |
| Share of body text kept | 80% | 91% |
| Tables kept | no | yes |

| Model | Median seconds per paper | Quotes found verbatim | Same decision on rerun |
|---|---|---|---|
| qwen3:4b | 7 | 61 of 79 | not tested |
| qwen3:8b | 26 | 67 of 80 | 10 of 10 |

Both models judged 8 of the 10 papers to meet all eight criteria. That looks lenient, most likely on IC6 (studio) and IC8 (evaluative judgement). Accuracy has not yet been measured: that needs the reviewers' full-text decisions on the 20-paper calibration set. Do not use the model's decisions until then.

## Known limits

- Scanned PDFs come out empty because OCR is off. `convert_log.json` flags them.
- Papers over 40,000 characters are cut. Criteria judged late in a long paper may then come out *cannot tell*.
- The prompt is written for this review's criteria. Using it for another review means rewriting `prompt.py` and validating it again.

## License

MIT (see LICENSE).
