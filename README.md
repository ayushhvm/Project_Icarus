# Project Icarus: Space Radiation Transcriptomic Biodosimetry Simulator

Project Icarus is an advanced bioinformatics and web dashboard project that bridges machine learning, human transcriptomics, and deep space radiation physics. It provides an end-to-end pipeline capable of identifying robust genetic biomarkers for ionizing radiation exposure and features an interactive mission planning simulator.

## Key Features

- **Transcriptomic Biodosimetry**: A Python-based machine learning pipeline utilizing Random Forests to classify radiation exposure levels based on human gene expression data.
- **Robust Cross-Validation**: Implements a strict Leave-One-Donor-Out (LODO) cross-validation strategy to prevent data leakage and ensure generalizability.
- **Biological Interpretability**: Utilizes SHAP (SHapley Additive exPlanations) and pathway enrichment analysis to biologically validate the machine learning model, independently discovering canonical radiation response genes like DDB2 and FDXR, and identifying the p53 signaling network as the primary response mechanism.
- **Interactive Mission Simulator**: A highly polished React frontend (built with Vite) that integrates deterministic SPENVIS space radiation data. Users can adjust mission duration, shielding material, and thickness to dynamically calculate cumulative dose, effective LET, and empirical health risk profiles (NSCR-based Excess Lifetime Cancer Risk, Cataract Risk, CNS Effects).

## Tech Stack

- **Backend & ML Pipeline**: Python, Pandas, Scikit-Learn, SciPy
- **Frontend Dashboard**: React, Vite, Framer Motion, Recharts, Tailwind CSS
- **Data Engineering**: Parquet, JSON data integration

## Structure

- `tool1_ml/`: Contains the end-to-end Python machine learning pipeline (Data Ingestion, Preprocessing, Differential Expression, Model Training, Validation, and Interpretation).
- `tool2_sim/`: Contains the physics-informed space radiation simulator engine (SPENVIS data parsing, shielding attenuation models).
- `scripts/`: Utilities for exporting backend computed data to JSON payloads for the frontend.
- `icarus-frontend/`: The interactive React web application.

## Getting Started

### Prerequisites

- Node.js (v18+)
- Python (3.11+)

### Running the Frontend Locally

```bash
cd icarus-frontend
npm install
npm run dev
```

Visit `http://localhost:5173` to interact with the Mission Control Dashboard.
