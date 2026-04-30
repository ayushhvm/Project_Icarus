"""
tool1_ml — Machine learning pipeline for radiation dose classification.

Phases:
    phase1_ingest       — GEO download, expression matrix, donor resolution
    phase2_cv_pipeline  — Master LODO loop orchestrator
    phase2_preprocess   — Fold-aware imputation and normalization
    phase3_de           — Fold-aware differential expression
    phase4_model        — Nested GridSearch + classification
    phase5_validation   — Permutation test
    phase6_interpret    — SHAP + pathway enrichment
"""
