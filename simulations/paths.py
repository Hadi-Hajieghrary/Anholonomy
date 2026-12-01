"""Canonical filesystem locations for simulations, papers, results, and outputs."""
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SIMULATIONS_ROOT = REPOSITORY_ROOT / "simulations"
PAPERS_ROOT = REPOSITORY_ROOT / "papers"
RESULTS_ROOT = REPOSITORY_ROOT / "results"
RESEARCH_ROOT = REPOSITORY_ROOT / "research"
PRESENTATIONS_ROOT = REPOSITORY_ROOT / "presentations"
GENERATED_ROOT = REPOSITORY_ROOT / "generated"
ARCHIVES_ROOT = REPOSITORY_ROOT / "archives"

PAPER1_ROOT = PAPERS_ROOT / "01_constraint_induced_sheaves"
PAPER2_ROOT = PAPERS_ROOT / "02_blind_harbor_tase"
PAPER1_MANUSCRIPT = PAPER1_ROOT / "manuscript"
PAPER2_MANUSCRIPT = PAPER2_ROOT / "manuscript"

TIER1_RESULTS = RESULTS_ROOT / "01_constraint_induced_sheaves"
TIER2_RESULTS = RESULTS_ROOT / "02_blind_harbor_tase"
SHARED_ANALYSIS_RESULTS = RESULTS_ROOT / "shared_analysis"
TIER2_S1_RESULTS = TIER2_RESULTS / "s1"
