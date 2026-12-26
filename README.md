# momentum-exit-risk

Technical report for **When should momentum investors delay a sale?
Volatility, drawdowns and selection risk in U.S. equities**
(Report 4, Version 1.0, December 2026).

- `momentum-exit-risk-technical-report.pdf` — the 18-page report
- `main.tex` — LaTeX source
- `main.pdf` — build output, identical to the named report PDF
- `report-style.sty` — shared report style
- `figures/` — the two report figures
- `code/` — selected analysis code for method inspection

## Build

```bash
tectonic -X compile main.tex
```

The output is `main.pdf`. Copy it to
`momentum-exit-risk-technical-report.pdf` after a successful build.

## Scope

This is a technical report, not a peer-reviewed publication. It reports a
retrospective historical simulation in U.S. dollars over the dates stated in the
text; no live or prospective performance is reported. The 27 research versions
form one adaptive research history and are not pooled as independent evidence.
Conditional inference and the strongest retrospective comparison are
descriptive, not a validated trading strategy.

## Data and code availability

The underlying price panel, membership and rate files, simulation outputs, and
replication archive are not publicly redistributed. `code/` contains three
audited scripts for method inspection only:

- `inference.py` reads derived wealth and a summary table; it does not contain data.
- `tail.py` reads derived wealth; it does not contain data.
- `replay.py` takes the archived engine and input directory as an argument; it
  contains no data and expects files that are not included.

None of those inputs is in this repository, and the scripts are not expected to
run without them. The data-packaging and paper-build scripts are also omitted.

## AI assistance

OpenAI Codex generated substantial portions of the simulation and analysis
code, ran the simulations, produced the figures, and edited the manuscript. The
author designed the study, wrote the manuscript, and carried out the numerical
checks. The 27-version research history and its numerical claims are reported
in the paper as conditional evidence; independent validation against a second
complete market database and peer review remain outstanding.

## Links

- Report PDF: https://muhammadomaransari.github.io/assets/papers/momentum-exit-risk-technical-report.pdf
- Portfolio: https://muhammadomaransari.github.io/papers.html

## License

Report text, LaTeX source, and figures: CC BY 4.0. See `LICENSE-paper.md`.
Code under `code/`: MIT. See `LICENSE`.
