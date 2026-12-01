#!/usr/bin/env python3
"""Repository-root entry point for the campaign replay harness.

The implementation lives in simulations/campaign_replay.py; this file only
delegates to it, so both commands behave identically:

  python3 campaign_replay.py --list
  python3 simulations/campaign_replay.py --list
"""
import runpy
import sys
from pathlib import Path

SIMULATIONS = Path(__file__).resolve().parent / "simulations"

if __name__ == "__main__":
    sys.path.insert(0, str(SIMULATIONS))
    runpy.run_path(str(SIMULATIONS / "campaign_replay.py"), run_name="__main__")
