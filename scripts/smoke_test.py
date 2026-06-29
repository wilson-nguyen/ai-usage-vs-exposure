#!/usr/bin/env python3
"""One-command reproducibility smoke test (no raw downloads required).

Runs against the COMMITTED files in data/processed/ only, so a fresh clone can
confirm in seconds that (1) the dependencies import, (2) the cached CSV files
load with the expected columns, and (3) the headline H2 logistic regression
fits and reproduces the embodiment result (physical_handson OR < 1).

The Parquet table is an optional extra check: it is loaded only if a Parquet
engine is available, and skipped with a note otherwise (the headline result
uses the CSVs, not the Parquet).

    python scripts/smoke_test.py

Exit status is non-zero only if a REQUIRED check fails.
"""
import sys
from pathlib import Path


def main():
    import numpy as np
    import pandas as pd
    import statsmodels.api as sm

    proc = Path(__file__).resolve().parents[1] / "data" / "processed"

    # (1) required CSVs load with the expected columns
    required_csv = {
        "health_tasks_consensus_labeled.csv": {
            "task_id", "O*NET-SOC Code", "used", "physical_handson",
            "liability_narrow", "phi_narrow", "clinical_judgment",
            "risk_severity", "administrative"},
        "health_tasks_base.csv": {"task_id", "used", "key"},
    }
    for fn, cols in required_csv.items():
        p = proc / fn
        assert p.exists(), f"missing committed file: data/processed/{fn}"
        df = pd.read_csv(p)
        assert len(df) > 0, f"{fn} is empty"
        miss = cols - set(df.columns)
        assert not miss, f"{fn} missing columns: {sorted(miss)}"
        print(f"  ok  {fn:38s} {df.shape[0]:5d} rows x {df.shape[1]} cols")

    # (2) headline H2 fit on the consensus labels (CSV; no Parquet needed)
    d = pd.read_csv(proc / "health_tasks_consensus_labeled.csv")
    barriers = ["physical_handson", "liability_narrow", "phi_narrow",
                "clinical_judgment", "risk_severity", "administrative"]
    X = sm.add_constant(d[barriers].astype(float))
    model = sm.Logit(d["used"].astype(int), X).fit(
        cov_type="cluster", cov_kwds={"groups": d["O*NET-SOC Code"]}, disp=0)
    or_phys = float(np.exp(model.params["physical_handson"]))
    print(f"  ok  H2 logit converged; physical_handson OR = {or_phys:.2f} (expect < 1)")
    assert or_phys < 1.0, "embodiment result not reproduced (OR should be < 1)"

    # (3) optional: Parquet table loads IF a Parquet engine is available
    pq = proc / "analytic_table.parquet"
    if pq.exists():
        try:
            n = len(pd.read_parquet(pq))
            print(f"  ok  analytic_table.parquet              {n:5d} rows")
        except Exception as exc:  # noqa: BLE001
            print(f"  --  analytic_table.parquet skipped (no Parquet engine available: {type(exc).__name__})")

    print("\nSMOKE TEST PASSED")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # noqa: BLE001
        print(f"\nSMOKE TEST FAILED: {exc}")
        sys.exit(1)