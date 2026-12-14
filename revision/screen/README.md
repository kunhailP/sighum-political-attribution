# How the three quotations were selected

This is a retrospective screen of selected extracts. It was designed after reading the examples. Searches included distinctive wording from the reference text. Counts describe the material inspected on 14 December 2026 and support no estimate of the frequency of quotation practices. The earlier ten whole pages in Table 2 have their own sampling history.

## Inputs and provenance

These four coordinate files derive from the supplied Ellipsis Lab pilot (archive SHA-256 `0108d342bd3805993bb0ddd554ad26cc284c130a9b69b692cb5c49153a69fac4`). The input carries no human judgments. The released columns omit working notes and volatile line numbers. Keep local copies of historical documents outside version control.

- `new_leads.csv` identifies 34 candidate URLs including the course. A shared family is a provisional grouping. The names have no inferential status.
- `window_register.csv` identifies 46 selected text blocks. Its digest uses UTF-8 after NFKC normalization, lowercasing, extraction of ASCII alphanumeric runs, and joining by single spaces. A digest applies to an extract, never a whole web page.
- `window_runs.csv` lists exact contiguous matches of at least four tokens. Positions start at zero and the end is exclusive. Use the union of covered positions when intervals overlap.
- `marker_edges.csv` locates 17 punctuation candidates. A forward alignment, an ambiguous boundary and a weak match are separate outcomes. The inclusion rule asks only whether the extract contains a mark. It does not rely on an automatically inferred gap size.

## Reproduction

From the repository root run `python revision/contrasts.py`. This recomputes selection and validates the four output files against the archived bytes. Use `--write` to regenerate these files. The main check also reconstructs the model choices from their scores before running these tests.

1. At 31 URLs, at least one recorded continuous run in paragraphs 172–177 covers eight or more tokens. Selection on distinctive phrases enriches this count.
2. Select extracts where one uninterrupted run spans all of paragraph 174 positions [79,98). Thirteen qualify. Four of those contain a visible ellipsis after normalization. This is a criterion on a local block. It cannot detect every omission, and the shared clause need not end the extract.
3. P28 and P29 reproduce the same 95 normalized quotation tokens on the same date with different bylines. Keep P28 as the cited copy. The direction of transmission is unknown. The resulting three cases allow a comparison of words preceding a shared labor clause.
4. Compare positions in the private-device concession [19,32), examples [32,40), minority-control clause [41,56), present comparison [56,61) and labor clause [79,98). These lexical probes sit inside the broader segments in Figure 1. Table 1 reports four of the probes. The examples show what Thiessen removed. At a 16-token cutoff the minority clause in P28 vanishes from the automatic count. This illustrates why a zero needs inspection.

## Separate check against local text

We reread the nine marked blocks from eight URLs, matching all 17 marker coordinates. Eight of nine normalized digests agreed. In P17_1, changing only the page-boundary numeral at offset 150 from 112 to 111 in a diagnostic copy reproduced the registered digest. The discrepancy does not affect the alignment or the three-case comparison. We kept the original register unchanged. The 37 unmarked blocks were screened from the released coordinates only.

The four blocks used to establish Table 1 have matching digests. For an independent local replay, use the same reference and course files as in the [source instructions](../README.md) and provide these UTF-8 quotation blocks under `private/sources/quotations/`. Include punctuation and omit the attribution and surrounding commentary.

| File | Where to locate the quotation | Tokens |
|---|---|---:|
| P01_1.txt | [OpenLearn](https://www.open.edu/openlearn/mod/oucontent/view.php?id=96151&section=4), first long quotation immediately before the Joy credit | 134 |
| P10_2.txt | [Thiessen](https://pandata.org/transhumanism-and-the-philosophy-of-the-elites/), second extract credited to Joy just before the discussion of coexistence | 137 |
| P28_1.txt | [Treadway](https://www.investing.com/analysis/really-brave-new-world-203088), opening quotation through the labor clause | 95 |
| P29_1.txt | [Bronx](https://bronx.com/really-brave-new-world/), parallel opening quotation | 95 |

Run `python revision/contrasts.py --quotes`. It compares normalized digests, recomputes maximal matches to all six source paragraphs, checks punctuation locations and verifies the common ending of P01 and P28. P10 continues beyond the clause. This optional step is separate from `check.py --source` so that the older private inputs remain usable.

## How to read the paired results

In `restoration_pairs.csv` the unit is a model and a wording on one text. A and E are the course quotation and the full internal restoration in the **same follow-up batch**. Mean is the maximum of mean semantic logits. Majority requires four votes from the six choice orders. The six numbered rows per model and wording report the individual permutations, coded 0 for alternative, 1 for cause and 2 for unspecified. They reuse the same scores. The aggregate directions persist within every order, while exact cancellation is specific to the two aggregation rules. `restoration_summary.csv` groups these records by rule and wording.

The citizen edit appears only in the initial batch. In `ellipsis_decisions.csv`, filter to group course and doc citizens, then compare S, R, L and composed for the same model and wording. The rewrite is a distinct context. The pilot's separate binary probe asked about labor and used additional fragments. It was never pooled with these three-way questions.
