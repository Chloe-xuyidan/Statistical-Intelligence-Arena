# Mayo Clinic Primary Biliary Cirrhosis Data

## Dataset overview

- **Dataset and context.** Patient records from the Mayo Clinic study of primary biliary cirrhosis, available as the UCI Cirrhosis Patient Survival Prediction dataset.
- **Why collect it?** The data combine a documented randomized-trial component, clinical measurements and follow-up endpoints. These features make it a useful resource for studying treatment comparisons and patient outcomes. The release also contains a separately identified non-trial group.
- **Contributor role and status.** This is a recommendation of an existing public dataset. The UCI and R survival documentation were reviewed. The UCI archive was downloaded on 2026-12-03 and the CSV's size, columns and treatment-group counts were inspected. This entry describes the complete source file.

### Data preview (first five rows)

First five records of `cirrhosis.csv` in source-file order; 8 of the 20 columns are shown. Values are unchanged. `Age` and `N_Days` are measured in days; status codes are defined below.

| ID | Drug | Age | Sex | N_Days | Status | Bilirubin | Albumin |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | D-penicillamine | 21464 | F | 400 | D | 14.5 | 2.6 |
| 2 | D-penicillamine | 20617 | F | 4500 | C | 1.1 | 4.14 |
| 3 | D-penicillamine | 25594 | M | 1012 | D | 1.4 | 3.48 |
| 4 | D-penicillamine | 19994 | F | 1925 | D | 1.8 | 2.54 |
| 5 | Placebo | 13918 | F | 1504 | CL | 3.4 | 3.53 |

## Origin and collection

The [UCI description](https://archive.ics.uci.edu/dataset/878/cirrhosis+patient+survival+prediction+dataset-1) attributes the data to a Mayo Clinic study conducted during 1974–1984. It describes 312 participants in a randomized placebo-controlled trial of D-penicillamine and another 106 patients followed outside the trial. The [R survival PBC documentation](https://stat.ethz.ch/R-manual/R-devel/library/survival/html/pbc.html) describes the same study groups and provides definitions for its representation of the data. UCI identifies [Dickson et al. (1989), “Prognosis in primary biliary cirrhosis: model for decision making”](https://pubmed.ncbi.nlm.nih.gov/2737595/) as the introductory publication.

The downloadable copy proposed here is **UCI dataset 878**, file `cirrhosis.csv`. It was located through Data Foundry's [dataset definition](https://github.com/TabArena/data-foundry/blob/114f8bf91b8c108d6fe6dca3a15fa29e0384bee2/datasets/_dev/tabarena-v0pt2/cirrhosis_patient_survival_prediction/dataset.py) and [curation record](https://github.com/TabArena/data-foundry/blob/114f8bf91b8c108d6fe6dca3a15fa29e0384bee2/curation/records/cirrhosis_patient_survival_prediction.md). Those links describe a processed five-year prediction version; this entry records the full UCI copy so future projects can choose the data preparation appropriate to their questions.

## Data contents

**Structure and size.** One CSV table, with one patient per row. Inspection of the downloaded file found 418 rows and 20 columns, including the identifier. `Drug` records D-penicillamine for 158 patients, placebo for 154, and a missing value for the 106 non-trial records.

| Field(s) | Meaning and units/coding | Timing or structural role |
| --- | --- | --- |
| `ID` | Patient identifier | Identifies source records |
| `Drug` | D-penicillamine or placebo | Trial treatment group; missing outside the trial |
| `N_Days` | Days from registration to death, transplantation or study analysis in July 1986 | Follow-up time, as defined by UCI |
| `Status` | `D`: death; `CL`: liver transplant; `C`: censored | Recorded follow-up status |
| `Age`, `Sex` | Age in days; sex coded F/M | Patient characteristics |
| `Ascites`, `Hepatomegaly`, `Spiders`, `Edema` | Clinical signs, with categories defined in the codebook | Clinical measurements |
| `Bilirubin`, `Cholesterol`, `Albumin`, `Copper`, `Alk_Phos`, `SGOT`, `Tryglicerides`, `Platelets`, `Prothrombin` | Laboratory measurements; units are listed in the UCI codebook | Clinical measurements |
| `Stage` | Histologic stage, 1–4 | Clinical assessment |

**Data-use notes.** The UCI record provides variable definitions and identifies `NA` as a missing-value code. The downloaded table retains missing values and textual categories. Its spelling `Tryglicerides` is preserved here. Data Foundry describes the clinical fields as measurements at registration and documents its own subsequent sample selection and outcome construction in the linked curation materials.

## Sharing and available materials

- **Sharing arrangement:** open download from the existing provider.
- **Data access:** [UCI dataset page and codebook](https://archive.ics.uci.edu/dataset/878/cirrhosis+patient+survival+prediction+dataset-1); [ZIP download](https://archive.ics.uci.edu/static/public/878/cirrhosis+patient+survival+prediction+dataset-1.zip).
- **Documentation:** the UCI study description and variable table, the R survival PBC documentation, and the linked Data Foundry definition and curation record.
- **Usage terms:** the UCI copy is labeled CC BY 4.0. Follow its attribution requirements and identify any modifications when reusing the data.
- **Available code and preparation:** Data Foundry provides loading and processing code in its linked `dataset.py`. For this entry, the UCI archive was downloaded and the source CSV inspected; no sample restriction, imputation, recoding or derived outcome is applied to the dataset being proposed. To access the table, download the ZIP, extract `cirrhosis.csv` and read it as a CSV, interpreting `NA` according to the codebook.
- **Retrieved file:** `cirrhosis.csv`, retrieved 2026-12-03; SHA-256 `24ae2d5bedbc59898e536b98b152da35bbbb0ed70a2afef0adac8b7c5c8c6d54`.
