"""Check the financial submission as both a live Excel model and cached preview."""
from contextlib import closing
from pathlib import Path

import pytest
from openpyxl import load_workbook


MODEL = Path(__file__).resolve().parents[3] / "docs/submission/financial-model.xlsx"


def test_sensitivity_spread_tracks_the_current_driver():
    with closing(load_workbook(MODEL, read_only=True)) as model, closing(
        load_workbook(MODEL, read_only=True, data_only=True)
    ) as preview:
        formulas = model["Sensitivity"]
        rows = preview["Sensitivity"].iter_rows(
            min_row=4, max_row=14, min_col=3, max_col=10, values_only=True
        )
        for row, (low, _, high, npv_low, _, npv_high, spread, slope) in enumerate(rows, 4):
            assert formulas[f"I{row}"].value == f"=ABS(H{row}-F{row})"
            assert spread == pytest.approx(abs(npv_high - npv_low), abs=0.01)
            assert spread == pytest.approx(abs((high - low) * slope), abs=0.01)
        assert round(preview["Sensitivity"]["I14"].value) == 412_773_324


def test_bank_returns_reconcile_to_annual_cash_flows():
    with closing(load_workbook(MODEL, read_only=True, data_only=True)) as preview:
        scenarios = preview["Scenarios"]
        cash = preview["Cash flows"]
        for col, first, expected_npv, expected_roi_pct in (
            ("C", 3, -5_644_267_921, -97.93),
            ("D", 7, -4_965_462_190, -73.65),
            ("E", 11, 1_198_676_772, 28.33),
        ):
            discount = preview["Inputs"][f"{col}4"].value
            flows = [cash.cell(21, first + year).value for year in range(4)]
            npv = sum(flow / (1 + discount) ** year for year, flow in enumerate(flows))
            roi = sum(flows) / scenarios[f"{col}15"].value
            assert scenarios[f"{col}16"].value == pytest.approx(npv, abs=0.01)
            assert scenarios[f"{col}17"].value == pytest.approx(roi, abs=1e-10)
            assert round(npv) == expected_npv
            assert round(roi * 100, 2) == expected_roi_pct
