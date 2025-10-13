# Temporal Reasoning for Clinical Guidelines

Reproducibility package by **Andrea Terenziani** (Politecnico di Torino, 2025).

---

## Overview
This repository contains the reproducibility package for the project *Temporal Reasoning for Clinical Guidelines*.
It implements a framework for temporal reasoning and optimization applied to clinical guideline data.

---

## Repository structure
- `src/linee_guida/_crea_test_.py` → generates test data and guideline matrices (saved in `lg_tests/`)  
- `src/linee_guida/_crea_queries.py` → generates queries
- `total_times/` → JSON files with temporal reasoning times for tests (main reproducibility focus)  
- `total_times_queries/` → JSON files with query timing results (main reproducibility focus)  
- `optim_matrix_tests/` → Excel files containing optimized matrices resulting from temporal reasoning  
- `src/linee_guida/services/regressione.py` → performs regression analyses on timing data
---
## Dependencies
Install only the essential libraries:
   ```bash
   pip install -r requirements.txt

For full development environment:
   ```bash
   pip install -r requirements_dev.txt

## How to reproduce
1. Clone the repository  
   ```bash
   git clone git@github.com:terenziani/Temporal_Reasoning_for_Clinical_Guidelines.git
   cd Temporal_Reasoning_for_Clinical_Guidelines
   ```
2. Run  
   ```bash
   python src/linee_guida/_crea_test_.py
   python src/linee_guida/_crea_queries.py
   python src/linee_guida/_main_.py
   ```

All generated results (Excel and JSON) will appear automatically in the folders described above.

---

## Citation
Terenziani, A. (2025). *Temporal Reasoning for Clinical Guidelines*. Politecnico di Torino. MIT License.
