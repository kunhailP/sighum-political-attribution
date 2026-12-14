# The Politics of an Ellipsis · author research packet F.6

Start with f6/paper.pdf. The English manuscript is anonymized for reading. The working packet is for author review and is not an anonymous submission. F.5 is included solely as a frozen pilot dependency. No claim of a first discovery, of human validation or of population frequency is made. The HEAL essay is treated as a web witness. Do not infer date priority from its displayed date. The Kurzweil Reader comparison is a separate source from the book identified in Joy's footnote. Only the table of contents of Anti-Tech was used.

## Starting from a clean unpack

Run from the folder containing this file with Python 3.10 or newer. Do not use -O. Core analysis needs neither a GPU nor internet access.

    sha256sum --check --quiet SHA256SUMS
    python3 check_f6.py
    python3 summary_f6.py
    python3 check_f6.py --pdf

The last command adds PyMuPDF. The core check recreates choices and tables from stored logits. It regenerates the artificial questions, tests the design balance and checks digests and comparisons for textual stimuli. Archive-only checks cannot verify omitted source material. Sources may have changed. For rebuilding the article use tectonic paper.tex inside f6/ with the shipped ACL style or conventional LaTeX with BibTeX. The figure uses the archived alignment in the pilot. The generator for that alignment, its coordinates and the previous score tables are included.

## What is new

Each batch has revision/NAME.py, NAME.csv, NAME-plan.md, NAME-lock.sha256 and model-specific NAME_MODEL.csv and .json under revision/results. Read the plans for the order of decisions. They were set locally, without external registration. SHA files verify versions but cannot date an experiment. The exploratory comparisons arose from reading the sources and earlier model results.

* square crosses acquisition and increase with machines and people. It has 216 constructed lists of four records each. Index order is initial control of machines (MO), initial control of people (PO), increased control of machines (MI), increased control of people (PI). The 12 even orderings balance every ordered pair of positions. The file square_votes.csv names a mismatch by what changed. Thus event means same object and a different event. Each matched square_pairs.csv line aligns the four possible locations of a reason. square_profiles.csv marks recovery of all four answers. The measurement is sentence attachment in a closed inventory.
* guard compares the exact O question to the F reminder on the 108 lists about a minority. It reuses square passages. It cannot enlarge the sample of documents.
* frames compares HEAL, the source paragraphs and published extracts. O targets the first acquisition of control of machines and I an increase in control over people. F requires explicit support for the acquisition and its reason. B asks whether the essay asks about or reports agreement. N asks for the writer's position on necessity. Direct and hypothetical endings are constructed. Occurrence counts are not human judgments.
* goal is a deliberately sought second passage from paragraph 121 and the Ray Kurzweil Reader. G locates the purpose of reform. E asks what the commentator accepts. J tests commitment to a specific political impossibility. Both added endings are counterfactual.
* coda repeats B with two changes to the question or response set. The code is question modifier then answer modifier. It also crosses earlier context and the reason in the newspaper and Joy. This was planned after the frames results. All prompts are retained even when the inputs repeat.
* F.5 handles the original alignment, the course and HEAL punctuation tests, the pair and invoice baselines. Please see PILOT-F5.md. The names W, J and other letters are local to their experiment.

Each raw row stores the three logits remapped to option meaning as s0, s1, s2. The options are in the generation scripts. A dash means no mechanical key. Mean logits and a stricter four-of-six rule are both preserved. A question mark means a tie or no required majority. Historical passages are an interpretive comparison. Repetitions serve as sensitivity checks rather than additional observations. The journal of research decisions and reviewer notes are in the [Korean review](f6/Review-KO.pdf).

## Local-source mode

    python3 check_f6.py --source --pdf

This adds beautifulsoup4 and the private files described in PILOT-F5.md. Add the PANDA article as PAN.html. BeautifulSoup paragraph indices use zero-based p tags. The restored course lead is courseFrame.txt. Use one space between sentences in the following UTF-8 transcriptions, no section numbers or page furniture. Leave punctuation as printed. Matched spans and input hashes protect against edition drift, but punctuation or Unicode can differ even when normalized alignment survives. Source links are supplied in sources-F6.csv and f6/references.bib. All files belong in private/sources and are excluded from this packet.

* s117.txt and s163.txt use the entire numbered paragraphs of the 1995 Washington Post, including the newspaper's {17} note mark and original typography. s121.txt ends immediately before 122.
* courseFrame.txt is the paragraph immediately preceding the OpenLearn section 4 quotation, from the report of AI supremacy to the introduction of the argument.
* RKR.txt is the quotation on printed page 224, viewer page 223, including outer curly double quotes, internal curly double quotes, curly apostrophes and spaced dots. RKRcomment.txt comprises exactly the next three sentences through the assessment of their relative balance. No full copyrighted passages are distributed.
* HEAL p[17] omits the first unrelated sentence in the two primary windows. The question version now includes its final question. The complete paragraph and the previous paragraph are additional checks. See revision/frames.py for the exact witness version and synthetic changes.

## Optional inference

Use a separate scratch copy for inference. Follow the offline checkpoint setup in PILOT-F5.md. The original device was one NVIDIA L40 with BF16 and the software versions in the JSON files. Model weights are not bundled. Move the fifteen new model JSON completion records out of the scratch results folder first, keeping archived originals safe. Each batch skips a checkpoint when its JSON is present. The square and guard batches regenerate without historical files. The other three need the local sources. Verify versions before running. Changing hardware, precision or batch layout may change scores near ties.

    python3 revision/square.py --run
    python3 revision/guard.py --run
    python3 revision/frames.py --run
    python3 revision/goal.py --run
    python3 revision/coda.py --run
    python3 revision/six_score.py --write --source
    python3 check_f6.py --source --pdf

Do not use --make to reconstruct missing historical texts. It only generates manifests given matching sources. If versions differ, archive the incoming comparisons separately. Tables should not be silently updated to match new editions.

