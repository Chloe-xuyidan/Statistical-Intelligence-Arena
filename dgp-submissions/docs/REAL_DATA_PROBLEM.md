# Contribute a real dataset

Help build StatArena's collection of real datasets for statistical research. We welcome datasets available from existing providers and datasets contributed by the people or teams who collect or hold them. Data can be openly downloadable, available by application, or shared directly under an arrangement with the contributor.

A proposal introduces one dataset: what it records, how it was collected, why it is worth collecting, and how it can be made available. Research questions and analysis tasks can be developed from the collected data later.

## 1. Introduce the dataset and its value

Give the dataset a clear name and describe the real-world setting it records. Briefly explain features that make it useful for research, such as the study design, variables, follow-up, repeated measurements, grouping, or collection setting.

State your connection to the data: for example, collector, custodian, collaborator, curator, or someone recommending an existing dataset. Describe its current state, such as already available, files inspected, being organized, or ready to share.

Possible research uses are welcome as optional suggestions. Link an existing entry if you are contributing a new release, additional documentation or an extension of a dataset already collected.

### Add a five-row preview

Place the first five rows of the offered version in the overview as a Markdown table, retaining the column names and row order. Identify the file or table shown. For wide data, select useful columns and note the selection; for multiple tables, show the main table and add other previews where helpful.

Use a preview suitable for the PR, such as a public or appropriately masked version, and describe any masking. A non-public preview can instead be provided to the maintainers through the agreed sharing route. If the files are still being prepared, the preview can be added later.

## 2. Describe its origin and collection

Explain who collected or maintains the data, its purpose, the setting and period, the observed people or units, and how the observations were obtained.

For an existing published dataset, use its study report, provider page or codebook and cite the relevant materials. Identify the original study and the copy or version being proposed, including any intermediary collection such as TabArena.

For data contributed by its collector or custodian, provide this description directly. A collection note, field definitions and an explanation of the files serve as dataset documentation. Include related publications or project materials when available; a paper or public dataset page is optional.

If there has been sampling, treatment assignment, follow-up, linkage or another important collection step, describe it as part of the collection process. Keep the account focused on the actual dataset.

## 3. Describe the available contents

State what each record represents, the number and format of files or tables, and the available size information. For data still being organized, give the current or approximate size and label it accordingly.

Introduce the main fields or groups of fields with their meanings, units, coding and timing where relevant. A short variable table is enough to start; an existing codebook can supply further detail.

Describe useful structure such as participant/group identifiers, time fields, repeated observations, treatment records, follow-up, weights and links between tables. Mention missing-value conventions and preparation already performed when they help a reader use the data.

Identify the version or portion being contributed. If it is an extract or a processed version, explain how it relates to the original collection. At this stage, document the available information so later researchers can choose suitable samples and variables.

## 4. Explain how the data will be shared

Choose the arrangement that fits the dataset:

| Arrangement | What to provide |
| --- | --- |
| Open download | Dataset/file link, version and stated license or usage terms. |
| Application or permission required | The provider or contact route, application steps and applicable use conditions. |
| Direct contribution | What files or access you can provide, the intended recipients/use, and how to coordinate delivery with the maintainers. |
| Provider-managed environment | How researchers or reviewers can access the data in that environment and what materials can be exchanged. |

Data origin and access are separate: a contributor's own dataset may be offered publicly or shared with agreed recipients. State the arrangement the contributor or custodian offers, including attribution and any relevant use or onward-sharing conditions. Details still being arranged can be marked “to be agreed with the maintainers.”

The PR records the dataset description and sharing arrangement. Data files are delivered through that arrangement. For non-public files, coordinate review and transfer directly with the maintainers rather than attaching them to the public PR.

List the supporting materials available now: variable descriptions, collection notes, loading scripts, notebooks or existing preparation code. They can be linked, included in the description, or provided with the data. State what has already been prepared and what you plan to provide next.

## 5. Submit and review the entry

Copy the [template](../../website/data-submissions/real-data/TEMPLATE.md) into `website/data-submissions/real-data/submissions/<dataset-slug>.md`. Use a lowercase, hyphenated filename and keep the four sections:

1. Dataset overview
2. Origin and collection
3. Data contents
4. Sharing and available materials

Use the [PR template](../../.github/PULL_REQUEST_TEMPLATE/real-data.md) to introduce the dataset and proposed sharing arrangement. A standard proposal adds or updates one dataset entry.

Reviewers consider the dataset's research value, whether the origin and contents are understandable, and how the proposed sharing can be carried out. The contributor and maintainers can complete documentation and agree on the data-delivery details in the review process. Once collected, the entry provides a common reference for future research and data preparation.

### Wording for a contributor's own data

The following is a fill-in illustration:

> Our team collected this dataset during [period] as part of [project/purpose]. Each record represents [unit], and the dataset includes [main information]. We can provide [files or access] for [intended use/recipients]. Delivery will be coordinated through [contact or arrangement]. The accompanying materials include [variable descriptions, collection notes or code].

The [Mayo PBC example](../../website/data-submissions/real-data/EXAMPLE.md) illustrates the open-download route. The same template supports directly contributed and permission-based data.
