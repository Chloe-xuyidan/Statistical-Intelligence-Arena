# One-year effect of D-penicillamine on death or liver transplantation in the Mayo PBC trial

## Research question

- **Question and population.** Among the 312 Mayo Clinic patients with primary biliary cirrhosis who participated in the randomized placebo-controlled trial, what was the average effect of assignment to D-penicillamine rather than placebo on the risk of death or liver transplantation within 365 days of registration? The estimand is the intention-to-treat average treatment effect over these randomized participants. The outcome is a binary one-year composite: death or transplantation by day 365.
- **Intended use.** This case compares ATE estimators and confidence intervals on a real randomized clinical-trial table. It tests whether covariate adjustment improves precision while preserving the randomized estimand. It does not claim that D-penicillamine is effective for current primary biliary cholangitis, and it does not turn the observational non-trial patients in the same file into a causal comparison.

## Study design and data source

- **Source and version.** The data are the [UCI Cirrhosis Patient Survival Prediction dataset, DOI 10.24432/C5R02G](https://archive.ics.uci.edu/dataset/878/cirrhosis+patient+survival+prediction+dataset-1), released under CC BY 4.0. The UCI description identifies the data as a Mayo Clinic study from 1974–1984, states that 312 patients participated in the randomized trial, and identifies `Drug` as D-penicillamine, placebo or missing for non-trial patients. The [R survival documentation](https://stat.ethz.ch/R-manual/R-devel/library/survival/html/pbc.html) independently describes the first 312 cases as participants in the randomized placebo-controlled trial and defines `time` as days from registration to death, transplantation or the July 1986 study analysis. The primary clinical source for the Mayo prognostic cohort is Dickson et al. (1989), [*Prognosis in primary biliary cirrhosis: model for decision making*](https://pubmed.ncbi.nlm.nih.gov/2737595/).
- **Design and timing.** The treatment assignment is `Drug`: `D-penicillamine` is (A=1), `Placebo` is (A=0). The trial participants are the 312 rows with one of those two values; the 106 additional observational patients are excluded before analysis. Baseline variables are the clinical measurements recorded at registration: age, sex, ascites, hepatomegaly, spiders, edema, bilirubin, cholesterol, albumin, copper, alkaline phosphatase, SGOT, triglycerides, platelets, prothrombin time and histologic stage. The outcome is constructed from the recorded follow-up: (Y=1) if `Status` is death (`D`) or liver transplant (`CL`) and `N_Days <= 365`, otherwise (Y=0). Every trial participant with `Status=C` has at least 365 days of follow-up in this release, so no censored participant is assigned (Y=0) before the one-year horizon is observed.
- **Analysis table.** Download `cirrhosis+patient+survival+prediction+dataset-1.zip`, extract `cirrhosis.csv`, verify its SHA-256 as `24ae2d5bedbc59898e536b98b152da35bbbb0ed70a2afef0adac8b7c5c8c6d54`, select the 312 randomized rows, and retain the original row values. The primary reference calculation uses only (A) and (Y), with no outcome-driven exclusions or transformations. The trial has 158 D-penicillamine and 154 placebo participants; nine and 13 respectively experience the one-year composite. There are missing baseline values in cholesterol (28), copper (2), triglycerides (30) and platelets (4). The unadjusted reference does not require those covariates. An adjusted method must state its deterministic missing-data rule and must not use (Y) to impute (X); a prespecified comparator may use numeric medians and categorical modes calculated within the analysis sample, together with missingness indicators.

## DAG and identification

- **Causal structure.** The randomization design supports the following compact graph:

```mermaid
flowchart LR
  X["X: baseline clinical measurements"] --> Y["Y: death or transplant by day 365"]
  A["A: randomized D-penicillamine assignment"] --> Y
  A --> M["M: post-assignment clinical course"]
  M --> Y
  U["U: unmeasured baseline prognosis"] --> Y
  U -. randomization independent .-> A
```

  Here (A) is `Drug`, (Y) is the one-year composite, and (X) maps to the registration variables listed above. (M) represents post-assignment disease course and treatment effects and is not an input. (U) represents baseline causes of prognosis that may be unmeasured. The arrow from (U) to (A) is absent by the randomized assignment claim; it is not an assumption that all prognostic variables were measured.
- **Assumptions and checks.** The primary estimand uses intention-to-treat assignment, consistency of the assigned treatment labels, no interference between patients, and complete one-year outcome ascertainment for the trial rows. Randomization identifies the finite-trial average contrast without conditional exchangeability from the observed (X). We check the treatment labels, arm counts, status values and follow-up condition in the reproduction script. The public file does not expose the allocation procedure, concealment details, treatment adherence or patient-level enrollment dates, so the proposal does not claim per-protocol effects, mediation effects or transportability beyond this historical Mayo trial population. The trial predates current primary biliary cholangitis treatment; this limits clinical extrapolation.

## Target estimand and reference estimate

- **Estimand.** Let (Y_i(1)) and (Y_i(0)) be the one-year death-or-transplant indicators under assignment to D-penicillamine and placebo. The target is the finite-trial ATE in risk-difference units:

  $$
  \tau=\frac{1}{312}\sum_{i=1}^{312}\{Y_i(1)-Y_i(0)\}.
  $$

  The estimand is reported as a probability difference, with negative values favoring D-penicillamine. It is an intention-to-treat effect over the 312 randomized participants, not an effect among compliers or a population-average effect for present-day patients.
- **Reference or alternative evaluation.** The unadjusted randomized contrast is the reference calculation: risk (9/158=0.05696) under D-penicillamine versus (13/154=0.08442) under placebo, giving a treatment-minus-control risk difference of **-0.02745** (about -2.75 percentage points). The reproducible Wald standard error is 0.02901 and the 95% interval is **[-0.08432, 0.02942]**. Fisher's two-sided test for the sharp null gives (p=0.3826). These numbers are an observed reference estimate with sampling uncertainty, not a known individual-level causal truth. The reference and interval use only the randomized trial rows and the declared one-year outcome.

## Benchmark comparison

- **Inputs, outputs and baseline.** Every method receives the same 312-row analysis table, the binary treatment assignment (A), the binary outcome (Y), and the documented baseline columns (X). It returns one ATE point estimate and one nominal 95% confidence interval for the risk difference (E[Y(1)-Y(0)]). The conventional baseline is the difference in arm-specific sample risks with the standard error and interval above. Covariate-adjusted estimators may use regression standardization, augmented inverse-probability weighting or another declared ATE procedure; they must keep treatment and outcome roles fixed and specify their missing-data handling before fitting.
- **Comparisons and limits.** Report the point estimate, interval, interval width, absolute deviation from the randomized reference point estimate, and whether the interval contains the reference interval's point estimate. A method may also report a randomization-based or robust interval, but it must label the method and target. Do not call closeness to the unadjusted estimate bias reduction: this is one realized trial with an uncertain reference. Do not report repeated-sampling coverage as if the real trial supplied repeated randomized worlds. Sensitivity analyses may compare the unadjusted and prespecified covariate-adjusted estimates, complete-case analysis, and an imputation-with-indicators rule; post-outcome selection, treatment-model tuning on (Y), and use of the 106 non-trial patients are outside the primary task.

## Materials and access

- **Permissions.** The UCI page states CC BY 4.0 for the downloadable dataset. Cite the UCI record, Dickson et al. (1989), the Mayo PBC study documentation and the UCI contributors. The proposal includes no raw patient rows, credentials or restricted files. The historical clinical source and current UCI copy are distinct references; the UCI release is the file used for the reproducible calculation.
- **Reproducibility.** The following script downloads the pinned UCI archive, verifies the file hash, constructs the randomized one-year outcome, writes the analysis table and computes the reference estimate. Run it with Python 3.12, NumPy and SciPy:

```bash
python3 -m venv /tmp/statarena-pbc-venv
/tmp/statarena-pbc-venv/bin/python -m pip install numpy==2.5.5 scipy==1.18.1
/tmp/statarena-pbc-venv/bin/python reproduce.py /tmp/statarena-pbc-output
```

  It reports 418 source rows, 312 randomized rows, 158 treated and 154 control participants, and the reference values above. The original Data Foundry entry is [cirrhosis_patient_survival_prediction](https://github.com/TabArena/data-foundry/blob/a2b9e5f291d9219ddf1eec4c05f5ebe01e9683b4/datasets/_dev/tabarena-v0pt2/cirrhosis_patient_survival_prediction/dataset.py), with its provenance and known historical-era limitation in the [curation record](https://github.com/TabArena/data-foundry/blob/a2b9e5f291d9219ddf1eec4c05f5ebe01e9683b4/curation/records/cirrhosis_patient_survival_prediction.md).

```python
"""Reproduce the public ATE calculation for the Mayo PBC trial subset."""
import csv, hashlib, io, json, math, platform, sys, urllib.request, zipfile
from pathlib import Path
import numpy as np
from scipy.stats import fisher_exact

URL = "https://archive.ics.uci.edu/static/public/878/cirrhosis+patient+survival+prediction+dataset-1.zip"
CSV_SHA256 = "24ae2d5bedbc59898e536b98b152da35bbbb0ed70a2afef0adac8b7c5c8c6d54"
HORIZON_DAYS = 365


def load(path: Path):
    if not path.exists():
        archive = urllib.request.urlopen(URL, timeout=60).read()
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            path.write_bytes(z.read("cirrhosis.csv"))
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != CSV_SHA256:
        raise ValueError("cirrhosis.csv differs from the pinned UCI release")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    trial = [r for r in rows if r["Drug"] in ("D-penicillamine", "Placebo")]
    if len(rows) != 418 or len(trial) != 312:
        raise ValueError("unexpected source or trial row count")
    if any(r["Status"] not in ("C", "CL", "D") for r in trial):
        raise ValueError("unexpected status")
    if any(r["Status"] == "C" and int(r["N_Days"]) < HORIZON_DAYS for r in trial):
        raise ValueError("a censored trial participant lacks one-year follow-up")
    for r in trial:
        r["A"] = int(r["Drug"] == "D-penicillamine")
        r["Y"] = int(r["Status"] in ("D", "CL") and int(r["N_Days"]) <= HORIZON_DAYS)
    return rows, trial


def main(out: Path):
    out.mkdir(parents=True, exist_ok=True)
    rows, trial = load(out / "cirrhosis.csv")
    arms = {a: [r for r in trial if r["A"] == a] for a in (0, 1)}
    n1, n0 = len(arms[1]), len(arms[0])
    y1, y0 = sum(r["Y"] for r in arms[1]), sum(r["Y"] for r in arms[0])
    p1, p0 = y1 / n1, y0 / n0
    rd = p1 - p0
    se = math.sqrt(p1 * (1 - p1) / n1 + p0 * (1 - p0) / n0)
    result = {
        "source_url": URL, "csv_sha256": CSV_SHA256,
        "rows_in_source": len(rows), "randomized_trial_rows": len(trial),
        "horizon_days": HORIZON_DAYS, "events_definition": "Status in {D, CL} and N_Days <= 365",
        "treated": {"label": "D-penicillamine", "n": n1, "events": y1, "risk": p1},
        "control": {"label": "Placebo", "n": n0, "events": y0, "risk": p0},
        "risk_difference_treatment_minus_control": rd,
        "wald_se": se, "wald_95_ci": [rd - 1.96 * se, rd + 1.96 * se],
        "fisher_two_sided_p": float(fisher_exact([[y1, n1-y1], [y0, n0-y0]], alternative="two-sided").pvalue),
        "versions": {"python": platform.python_version(), "numpy": np.__version__},
    }
    fields = ["ID", "A", "Y", "N_Days", "Status", "Age", "Sex", "Ascites", "Hepatomegaly", "Spiders", "Edema", "Bilirubin", "Albumin", "Copper", "Alk_Phos", "SGOT", "Tryglicerides", "Platelets", "Prothrombin", "Stage"]
    with (out / "trial_analysis.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for r in trial: w.writerow({k: r.get(k, "") for k in fields})
    (out / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1] if len(sys.argv) > 1 else "pbc-ate-output"))
```
