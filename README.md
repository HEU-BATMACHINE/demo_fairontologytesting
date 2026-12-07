
# FAIR Ontology Testing Demo

[](https://github.com/HEU-BATMACHINE/demo_fairontologytesting/actions/workflows/fair_ontology_quality_check.yml)

This repository demonstrates a **Continuous Integration (CI) pipeline for validating ontologies** using the [FOOPS\! (FAIR Ontology OnPS\!)](https://github.com/oeg-upm/fair_ontologies) tool. It automatically assesses ontology files for FAIR principles (Findable, Accessible, Interoperable, Reusable) whenever code is pushed.

## 🚀 How It Works

1.  **Add Ontologies:** Place your `.ttl`, `.owl`, or `.rdf` files anywhere in the repository (e.g., inside `ontologies/`).
2.  **Automatic Scan:** The GitHub Action runs automatically on every `push` or `pull_request`.
3.  **Get Reports:** Follow the instructions below to view the latest scores.

## 🔋 BATMACHINE FAIR profile

Each ontology gets four results:

| Column | What it is |
| :--- | :--- |
| **FOOPS score** | FOOPS's original overall score, unchanged. For a local file FOOPS runs only its file checks; the web checks (content negotiation, URI resolution, registries) only run when FOOPS assesses a public ontology URI. So for our private files the FOOPS and BATMACHINE scores are normally the same. |
| **BATMACHINE score** | FOOPS checks minus those that don't apply to a private ontology. The status colour follows this score. |
| **SHACL** | Validation against our own requirements in [`shapes/batmachine_ontology_shapes.ttl`](shapes/batmachine_ontology_shapes.ttl). |
| **ROBOT** | Extra quality check, not part of FAIR or the scores. [ROBOT](https://robot.obolibrary.org/) checks: logical consistency and unsatisfiable classes (HermiT reasoner), OWL 2 DL profile, and a quality report using the rules in [`robot/report_profile.txt`](robot/report_profile.txt). |

* **Excluded checks** are listed with their reasons in [`fair_profile.json`](fair_profile.json). Edit that file to change the profile.
* **SHACL shapes:** `sh:Violation` means required, `sh:Warning` means recommended. Files in `shapes/` are not scored as ontologies.
* **ROBOT report rules:** only generic rules are enabled (duplicate/multiple labels, whitespace, deprecated references, equivalent classes). OBO-specific rules, and checks SHACL already does, are left out. Raw ROBOT output is in the `robot_results/` folder of the artifact.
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
