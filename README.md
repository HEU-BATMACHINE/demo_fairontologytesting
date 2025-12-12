-----

# FAIR Ontology Testing Demo

[](https://github.com/HEU-BATMACHINE/demo_fairontologytesting/actions/workflows/fair_ontology_quality_check.yml)

This repository demonstrates a **Continuous Integration (CI) pipeline for validating ontologies** using the [FOOPS\! (FAIR Ontology OnPS\!)](https://github.com/oeg-upm/fair_ontologies) tool. It automatically assesses ontology files for FAIR principles (Findable, Accessible, Interoperable, Reusable) whenever code is pushed.

## 🚀 How It Works

1.  **Add Ontologies:** Place your `.ttl`, `.owl`, or `.rdf` files anywhere in the repository (e.g., inside `ontologies/`).
2.  **Automatic Scan:** The GitHub Action runs automatically on every `push` or `pull_request`.
3.  **Get Reports:**
      * **On PRs:** The bot posts a comment with the quality score.
      * **On Main:** The table below is automatically updated with the latest scores.
      * **In Actions:** Detailed JSON reports are available as build artifacts.

## 📂 Project Structure

  * `.github/workflows/`: Contains the CI automation scripts.
  * `ontologies/`: Directory containing sample ontologies (Pass, Fail, and Warning examples).
  * `README.md`: This dashboard (automatically updated).

-----

## 📊 Ontology Quality Status

*(This table is automatically updated by the GitHub Action on every push to main)*
[![FAIR Ontology Quality Check (All Files)](https://github.com/HEU-BATMACHINE/demo_fairontologytesting/actions/workflows/fair_ontology_quality_check.yml/badge.svg)](https://github.com/HEU-BATMACHINE/demo_fairontologytesting/actions/workflows/fair_ontology_quality_check.yml)
