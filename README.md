
# FAIR Ontology Testing Demo

[](https://github.com/HEU-BATMACHINE/demo_fairontologytesting/actions/workflows/fair_ontology_quality_check.yml)

This repository demonstrates a **Continuous Integration (CI) pipeline for validating ontologies** using the [FOOPS\! (FAIR Ontology OnPS\!)](https://github.com/oeg-upm/fair_ontologies) tool. It automatically assesses ontology files for FAIR principles (Findable, Accessible, Interoperable, Reusable) whenever code is pushed.

## 🚀 How It Works

1.  **Add Ontologies:** Place your `.ttl`, `.owl`, or `.rdf` files anywhere in the repository (e.g., inside `ontologies/`).
2.  **Automatic Scan:** The GitHub Action runs automatically on every `push` or `pull_request`.
3.  **Get Reports:** Follow the instructions below to view the latest scores.

## 🔋 BATMACHINE FAIR profile

Each ontology gets three results:

| Column | What it is |
| :--- | :--- |
| **FOOPS score** | FOOPS's original overall score, unchanged. For a local file FOOPS runs only its file checks; the web checks (content negotiation, URI resolution, registries) only run when FOOPS assesses a public ontology URI. |
| **BATMACHINE score** | The same FOOPS results, minus the checks BATMACHINE does not require (see `fair_profile.json`). The status colour follows this score. |
| **SHACL** | Validation against our own requirements in [`shapes/batmachine_ontology_shapes.ttl`](shapes/batmachine_ontology_shapes.ttl). |

* **BATMACHINE public ontologies** (FOM, NETZSCH, TEKNIKER, SKZ, MATHIS, equipment, SINTEF viscometer) are downloaded fresh from the `HEU-BATMACHINE` repositories on every run, into `ontologies/external/` (not committed). Add more in the "Download BATMACHINE Ontologies" step of the workflow.
* **Excluded checks** are listed with their reasons in [`fair_profile.json`](fair_profile.json). Edit that file to change the profile.
* **SHACL shapes:** `sh:Violation` means required, `sh:Warning` means recommended. Files in `shapes/` are not scored as ontologies.
* The report is built by [`scripts/fair_report.py`](scripts/fair_report.py). The pipeline only reports; it never fails the build.
-----

## 📊 How to View the Report

To view the latest quality scores and status table:

1.  Click the **Actions** tab at the top of this repository.
2.  Select the **"FAIR Ontology Quality Check (All Files)"** workflow from the left sidebar.
3.  Click the **title of the latest run** in the list (usually the commit message).
4.  **Scroll to the very bottom** of the page.
      * You will see the **FAIR Ontology Quality Report** table.
      * Under **Artifacts**, you can download `fair-validation-results` to see the full JSON output for debugging.
