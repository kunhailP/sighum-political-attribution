# The Politics of an Ellipsis

**Who Controls the Machines in Quotations of Kaczynski?**

Working paper F.6 · 14 December 2026 · Exploratory research

[Read the paper](f6/paper.pdf) · [LaTeX](f6/paper.tex) · [Reproduce the results](F6-REPRODUCTION.md) · [Source register](sources-F6.csv)

**한국어 자료**　[수정 내용과 모의 심사서](f6/Review-KO.pdf) · [원문 검토표 29개 항목](F6-review-KO.csv)

When a writer quotes Kaczynski twice, five words about the present disappear the second time. The commentary brings the claim back and asks whether only a small elite could control large systems. Recording that question as an assertion would turn a dispute into apparent agreement.

We trace the difference between a quotation, a reported claim and a writer’s own commitment. A second comparison asks which event a reason explains. Did a minority first gain control of machines, or did it gain more control over people?

## Evidence in the paper

| Read | Inspect | Main question |
| --- | --- | --- |
| §§2–3 · Political argument and textual alignment | [Quotation spans](revision/results/quotation_regions.csv) · [Two uses in the HEAL essay](revision/results/focus_witness.csv) | Which qualification survives inside quotation marks? |
| §4 · Attribution | [Speech and necessity](revision/results/frames_summary.csv) · [Kurzweil comparison](revision/results/goal_summary.csv) | Who asks, reports or endorses the claim? |
| §5 · Causes of political change | [Matched passages](revision/results/frames_pairs.csv) · [Context checks](revision/results/coda_summary.csv) | Does a stated reason for an increase get assigned to the origin of power? |
| §5 · Four-event controls | [Design](revision/square-plan.md) · [Results](revision/results/square_summary.csv) · [Evidence reminder](revision/results/guard_summary.csv) | How often are all four records correct together? |

In the constructed passages with a single stated reason, three models selected it for the correct event in **1,147 of 1,152** comparisons. Just **84 of those 1,152** sets were correct on all four questions. The other three answers needed to leave a cause unspecified. The counts combine repeated readings of controlled texts. They do not estimate the prevalence of historical interpretations.

## Verify the archive

From the repository root with Python 3.10 or later, run

```sh
sha256sum --check --quiet SHA256SUMS
python3 check_f6.py
python3 summary_f6.py
```

The core checks use stored logits and the Python standard library. To inspect the PDF as well, install PyMuPDF and run `python3 check_f6.py --pdf`. The [reproduction guide](F6-REPRODUCTION.md) separates these checks from the optional source and GPU runs.

**Research status.** F.6 is an AI-assisted working paper. The Korean review is a self-review. The historical readings await independent assessment. The HEAL web edition does not establish a date of first circulation. The discussion of Fleming’s *Anti-Tech* uses its contents listing. No private reader responses, full source articles, credentials or model weights are included.

The archived input manifests, plans and programs retain their original bytes so the recorded SHA-256 digests can be verified.

## Earlier versions

- [F.5 manuscript](f5/paper.pdf) and [pilot methods](PILOT-F5.md)
- [F.4 manuscript](revision/article/paper.pdf), [overview](revision/Overview.pdf) and [reproduction guide](revision/README.md)
- [Study E](reception/article/paper.pdf) and [baseline study](paper/paper.pdf)

[Earlier project documentation](docs/Research-history.md)
