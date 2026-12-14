# What Survives an Ellipsis?

**Tracing Claims about Power in Quotations of Kaczynski**

Working paper F.11, 14 December 2026. Prepared for author review. No acceptance or submission is claimed.

[Anonymous manuscript](f11/paper.pdf) · [LaTeX](f11/paper.tex) · [Reproduction guide](F11-REPRODUCTION.md) · [Source register](sources-F6.csv) · [한국어 복구 안내](docs/Restore-F11-KO.md)

A writer quotes the same passage twice. Five words comparing the future with the present disappear the second time. The writer attributes the comparison to Kaczynski two sentences later and then asks whether only an elite could control large systems. Which parts belong in a record of the debate, and whose position would a model record?

## Evidence

| Question | Evidence in this revision |
| --- | --- |
| Where do the missing words return? | [Two quotations](f11/quotation.pdf) and [the aligned spans](revision/results/focus_witness.csv) |
| Where does OpenLearn change scenarios? | [The cut](f11/gap.pdf) and [the underlying matches](revision/results/ellipsis_matches.csv) |
| Can changing the question change the political claim? | [Nine passages, 27 pairs](F10-wording.csv) and [prompt source](revision/frames.py) |
| Does the stated reason explain how power began or how it grew? | [Four-event comparison](f11/events.pdf) and [paired counts](F11-pairs.csv) |
| What changes with option order or aggregation? | [Complete sensitivity table](F11-order.csv) and [computation](F11_sensitivity.py) |

The constructed experiment places one reason in each of 192 passages. Independent questions recover 1,147 of 1,152 correct causal links but propose 3,410. Only 84 sets of four answers are fully correct. These repeated measurements do not estimate error rates in historical sources.

## Check the working paper

From the repository root with Python 3.10 or newer, run

    python3 scripts/verify_f11.py

The verification script checks both SHA-256 manifests, replays the archived decisions and checks the F.11 tables. It needs no network, GPU, model files or private text. To return to this version in a fresh folder at any time, clone the release tag.

    git clone --branch f11 --single-branch https://github.com/kunhailP/sighum-political-attribution.git ellipsis-f11

Use `python3 scripts/verify_f11.py --pdf` with PyMuPDF for the document checks. The [original F.6 packet](F6-REPRODUCTION.md), [F.6 manuscript](f6/paper.pdf) and historical score files are unchanged. Some early study files in this branch use separate designs and samples. Use the F.11 guide to identify the evidence for this paper.

## Scope

The working paper discloses AI assistance with design, source discovery, interpretation, code and drafting. The author reviewed 28 of 29 items on a source register, with Joy still open. Spariosu was revisited outside that register. No independent reader judgments are reported. The reference to Fleming's 2026 book is limited to the table of contents. The research archive and this repository carry public provenance and are unsuitable for anonymous upload.
