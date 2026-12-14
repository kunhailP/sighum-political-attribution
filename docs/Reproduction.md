# Reproduction guide

## Verify the published snapshot

Use a clean checkout on Linux with Python 3.12 and GNU Coreutils. The default check uses only the Python standard library and sha256sum. It rewrites derived tables, forms and LaTeX from their sources, and checks their bytes against the original files.

```bash
python scripts/check.py
git status --short
```

The first experiment includes 68,694 question-by-model records across primary and diagnostic conditions. The second adds 12,800 records across five models, with four questions per passage and a matched adviser-first check. These are repeated observations over constructed materials. They do not count independent historical documents.

| Paper | Evidence | Check |
| --- | --- | --- |
| Table 1 | [Exact reuse by paragraph](../study/history/results/sweep.csv) | Replay position counts from stored matches. |
| Tables 2–5 | [Speaker grid](../study/data/control.jsonl) and [model results](../study/results/overview.csv) | Compare two oriented answers at a time. |
| Table 6 | [Two decisions per speaker](../scope/summary.csv) | Flip each of four claims separately, holding the question fixed. |
| Table 7 | [Question format](../study/results/all_interfaces.csv) | Compare disagreement rates and accuracy on matching passages. |
| Table 8 | [Three passage windows](../study/results/windows_manifest.csv) | Inspect choices against the proposed reading. |

To rebuild only the historical coverage tables, run the following commands. Replaying saved positions verifies arithmetic. A new comparison with the original articles requires separate access to the cited editions.

```bash
(cd study/history && python align.py && python probes.py)
```

## Rebuild the paper and chart

Edit [template.in](../paper/template.in) for prose. The assembly script inserts rows from the two experiments. The PDF check is optional and needs PyMuPDF. Tectonic 0.17.0 may need its resource bundle on first use.

```bash
python scripts/assemble.py
python scripts/figure.py
(cd paper && tectonic --keep-logs --keep-intermediates paper.tex)
python scripts/check.py --pdf
```

## Repeat model inference

Use a separate checkout. New inference overwrites saved scores and run metadata. The published checksums describe the original run. The [first experiment](../study/README.md) documents model revisions, how to install checkpoints and how to replay the statistical analyses. To refresh the LaTeX figure after running study/compute.sh, copy study/paper/measurement.pdf into paper/.

The second experiment reuses the same weights and inference functions. Set CHECKPOINT_PARENT to the folder containing the models directory if weights are stored outside study/. The original runs used one NVIDIA L40, PyTorch 2.8.0 and Transformers 4.57.3. Near ties may vary with device, batching and numerical precision.

```bash
(cd scope && python generate.py)
python scope/inference.py roberta deberta phi qwen olmo
python scope/reorder.py
python scope/analyze.py
python scope/front.py
python scripts/assemble.py
python scripts/figure.py
```

For an optional future external comparison, `python scripts/external.py export` creates shuffled synthetic questions locally without answers. No network calls are made. Both option orders are included. The scoring rule for discrete A/B replies differs from the local logit-margin rule. No commercial-model results are reported.

## Human reading tools

[Reader instructions in Korean](../reading/README.md) describe how to distribute the blank forms. Use disposable data to test them with Playwright Python and Chromium installed.

```bash
python reading/build.py
python scripts/author.py
python tests/author.py
python tests/browser.py
```

## Data and attribution

- The [bibliography audit](../review/Sources.csv) distinguishes metadata checks from source reading. No claims of scholarly priority over Sean Fleming’s book are made. The relevant chapter texts still require review.
- [Source URLs and hashes](../study/history/results/pages.csv) describe snapshots used for alignment. Some sources require subscriptions. Textual positions can change on revised pages.
- The news check uses [DirectQuote](https://github.com/THUNLP-MT/DirectQuote). Original news inputs and recombined paragraphs are excluded. Obtain authorized copies for fresh inference.
- The [ACL style files](https://github.com/acl-org/acl-style-files) retain the notices supplied with them. The models and external materials remain subject to their respective terms.
- The manuscript discloses OpenAI Codex assistance with design, programming, preparation of materials, source review, interpretation and writing. Qwen3 and OLMo 3 commented on earlier drafts. Those diagnostics provide no independent human review.
- The public Git history begins with a curated research snapshot. The locally recorded exploratory design is available in [the design notes](../scope/design.md). No public preregistration was made.
