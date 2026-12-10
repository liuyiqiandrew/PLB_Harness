Designing a Reviewer for Physics Models on PhysLiteBench
Project 2 report draft by Yue Pan and Andrew Liu

Upload this ZIP as a new Overleaf project. The main document is main.tex.
The project uses pdfLaTeX and BibTeX. To compile locally, run

    latexmk -pdf main.tex

The ICML 2026 preprint style and bibliography style are the versions used
for the Project 1 report. Both figures are vector graphics generated from
their editable TeX sources. The PDF includes the references on page four.

Experiment records

The links under Data and code in the paper point to frozen versions of
the original benchmark and review experiments. The two data files here
support comparisons that draw on more than one set of review outcomes.

matched-reviews.csv joins the 39 replication drafts to the subsequent
factorial run by draft ID. An outcome of 1 denotes an on-time pass.
replacement_cohort identifies the 12 pilot and 27 follow-up drafts.
The first full-review column comes from the archived Project 2 analysis
fresh-review-diagnostics-pilots-20261202/follow-up/replace-inadequate-component.
The full_factorial_repeat column is the fresh-check-replace condition in
the published factorial review records.

expanded-review-evidence.json contains aggregate natural-completion
outcomes and the task-bootstrap interval for the earlier 100-task study.
It records the experiment identifier and the checksum of its source.
