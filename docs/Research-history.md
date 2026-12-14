# The Politics of an Ellipsis

**Research branch · Working paper F.4**　[Paper](../revision/article/paper.pdf) · [Overview](../revision/Overview.pdf) · [Reproduction](../revision/README.md) · [한국어 대화형 검토서](../revision/Review.html)

Three quotations share the same 19 tokens about labor. One leaves out who controls large systems, another names a minority, and a third also says this concentration already exists. On one quotation, restoring a missing passage leaves the total number of causal answers at seven of twelve. Eight individual answers change.

[Quotation comparison](../revision/results/quotation_regions.csv) · [Matched responses](../revision/results/restoration_pairs.csv) · [Selection and replication](../revision/screen/README.md) · [Source checks](../revision/source-audit.csv)

Run `python revision/check.py` from this directory. This branch reports exploratory readings and model responses. There are no independent human labels. The author materials and repository history identify the project and should stay separate from the anonymous manuscript.

Earlier studies are retained below.

---

# Where the Quotation Ends

**Research branch · Working paper E**　[Read the new paper](../reception/article/paper.pdf) · [Evidence and checks](../reception/README.md) · [한국어 사료 검토](../reception/Interpretation.ko.md)

Study E follows a single historical paragraph across six quotations. To verify it from this checkout, run `python reception/check.py`. The material below describes the separate baseline study on the main branch.

---

# Who Decides What?

**Testing the Attribution of Control in the Reception of the Unabomber Manifesto**

[Read the paper](../paper/paper.pdf) · [Reproduce the results](../docs/Reproduction.md) · [Inspect the evidence](../review/Sources.csv) · [한국어 안내](../docs/Korean.md)

An algorithm decides a housing application. A board sets the rules. Who controls the outcome, and what power does the applicant have? A reader can correctly identify both decision makers and still miss the applicant’s dependence.

This project studies how later writers interpret two scenarios in a 1995 political text. One concerns the loss of a practical ability to take decisions back from machines. The other asks which people retain control over large systems. We trace how five writers quote, combine and summarize those possibilities, then test what five NLP systems preserve when the speaker or the decision changes.

> **Research status** · Working paper, December 2026. The controlled experiments are complete. The historical interpretations await independent human assessment. No publication or acceptance is claimed.

## What the models miss

In 512 controlled passages, two speakers each describe an individual decision and the rule governing future decisions. Exactly half the time, a speaker assigns those two powers to different actors. All five systems recover a smaller share.

![Share of cases assigned to different actors by each model. Estimates span 22.7 to 45.5 percent. The designed share is 50 percent.](../docs/authority.svg)

Qwen3 answers **94.7%** of individual questions correctly. Yet when we keep the question and its answer fixed, changing that speaker’s other claim flips **72 of 1,024** answers. Changing the other speaker’s claim about the same decision flips **106 of 1,024**. The interventions test sensitivity to context on a constructed grid. They cannot establish how often writers misrepresent historical sources.

[Five-model results](../scope/summary.csv) · [Design and tie rules](../scope/design.md) · [Adviser-first check](../scope/front.csv)

## A case for close reading

A 2026 [Boston Globe column](https://www.bostonglobe.com/2026/05/10/opinion/unabomber-ted-kaczynski-cult-hero/) has no eight-token match with [paragraph 174](https://www.washingtonpost.com/archive/politics/1995/09/19/industrial-society-and-its-future-part-7-of-10/6fef6e18-5a7d-401b-bfac-410749b75b9e/). A shorter quotation still names the elite. The harder question is whether the writer links delegation to increased dependence on existing controllers, or simply juxtaposes two risks. Each reading has different implications for the history of the argument.

The [source map](../study/history/results/pages.csv), [overlap counts](../study/history/results/sweep.csv) and [Korean reading notes](../theory/Close-reading-ko.md) make that interpretation open to inspection.

## Reproduce locally

From a clean checkout with Python 3.12 and GNU Coreutils, run the following command. It checks the study files, recomputes paired results from saved scores and rebuilds the tables and blank reading forms. This path runs offline without a GPU or API key.

```bash
python scripts/check.py
```

| Research question | Materials |
| --- | --- |
| When do models conflate two speakers? | [2,304 passages](../study/README.md) · [Paired results](../study/results/overview.csv) |
| Can a question change the measured rate of disagreement? | [Paired and direct questions](../study/results/all_interfaces.csv) |
| When do models conflate two decisions? | [512 passages](../scope/generate.py) · [Per-item margins](../scope/results) |
| What can the historical examples establish? | [Source audit](../review/Sources.csv) · [Protocol](../reading/README.md) |
| How was the manuscript built? | [LaTeX](../paper/paper.tex) · [References](../paper/references.bib) · [Build instructions](../docs/Reproduction.md) |

## Research integrity

The historical readings are provisional. The examples were selected after inspection. The analyses do not estimate audience beliefs, a film’s influence or the prevalence of a reading in the press. The project examines political texts critically and does not endorse violence.

Only blank forms are distributed. Keep responses private. The release excludes third-party articles, recordings, book chapters, model weights and reader data. See [data and attribution notes](../docs/Reproduction.md#data-and-attribution) for provenance, limits and AI assistance.
