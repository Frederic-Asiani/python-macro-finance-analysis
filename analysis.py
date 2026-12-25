"""Reproduce the fiscal-space comparison using the cached WEO extract.

Usage: python analysis.py [--input data/weo_2015_2024.csv]
Requires pandas, numpy, matplotlib. Outputs JSON, CSV and publication-ready charts.
No network connection is required; run extract.py separately only to refresh data.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
FIELDS = ["gross_debt_pct_gdp", "net_lending_pct_gdp", "inflation_pct"]
COUNTRIES = ["COD", "KEN", "RWA", "ZMB"]
COUNTRY_FR = dict(COD="RDC", KEN="Kenya", RWA="Rwanda", ZMB="Zambie")
YEARS = list(range(2015, 2025))
BG, CARD, INK, MUTED, GRID = "#101B27", "#152536", "#EAF3F9", "#AABDCB", "#344A5C"
COLORS = dict(COD="#32D6E8", KEN="#FFBB72", RWA="#9AACF5", ZMB="#82D3A0")
LINESTYLES = dict(COD="-", KEN="--", RWA=":", ZMB="-.")
LABELS = {
    "gross_debt_pct_gdp": "Dette brute des administrations publiques (% du PIB)",
    "net_lending_pct_gdp": "Solde net prêt/emprunt des administrations (% du PIB)",
    "inflation_pct": "Inflation moyenne des prix à la consommation (%)",
}

def read_data(path: Path) -> tuple[pd.DataFrame, dict]:
    df = pd.read_csv(path)
    required = {"iso3", "country", "year", *FIELDS}
    if not required.issubset(df.columns):
        raise ValueError(f"Missing columns: {required - set(df.columns)}")
    if df.duplicated(["iso3", "year"]).any():
        raise ValueError("Duplicate economy-year key")
    observed = set(map(tuple, df[["iso3", "year"]].itertuples(index=False, name=None)))
    expected = {(c, y) for c in COUNTRIES for y in YEARS}
    if observed != expected:
        raise ValueError(f"Unexpected keys: missing={expected-observed}, extra={observed-expected}")
    numeric = df[FIELDS].apply(pd.to_numeric, errors="coerce")
    # Data checks: no silent imputation, no impossible negative gross debt,
    # no lost source values in this documented extract.
    if numeric.isna().any().any() or not np.isfinite(numeric.to_numpy()).all():
        raise ValueError("Incomplete or non-numeric source observations; refresh and review")
    if (numeric["gross_debt_pct_gdp"] < 0).any():
        raise ValueError("Negative gross-debt ratio")
    df[FIELDS] = numeric
    if (df.groupby("iso3")["country"].nunique() != 1).any():
        raise ValueError("Inconsistent country names")
    df = df.sort_values(["iso3", "year"]).reset_index(drop=True)
    return df, {
        "rows": int(len(df)),
        "indicator_cells": int(df[FIELDS].size),
        "missing_indicator_cells": int(df[FIELDS].isna().sum().sum()),
        "duplicate_keys": int(df.duplicated(["iso3", "year"]).sum()),
        "annual_coverage": {k: int(v) for k, v in df.groupby("iso3")["year"].nunique().items()},
    }

def derive(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Ratios are never added across economies; differences are percentage points."""
    data = df.copy()
    for field in FIELDS:
        data[f"{field}_change_pp"] = data.groupby("iso3")[field].diff()
    # Strict common-year cross-section; not a regional aggregate.
    latest = data.loc[data["year"].eq(YEARS[-1]), ["iso3", "country", *FIELDS]].copy()
    start = data.loc[data["year"].eq(YEARS[0]), ["iso3", *FIELDS]].set_index("iso3")
    latest["debt_change_2015_2024_pp"] = latest["gross_debt_pct_gdp"] - latest["iso3"].map(start["gross_debt_pct_gdp"])
    latest["inflation_change_2023_2024_pp"] = latest["inflation_pct"] - latest["iso3"].map(
        data.loc[data["year"].eq(2023)].set_index("iso3")["inflation_pct"]
    )
    latest["fiscal_balance_change_2015_2024_pp"] = latest["net_lending_pct_gdp"] - latest["iso3"].map(start["net_lending_pct_gdp"])
    latest = latest.round(3)
    return data, latest

def prepare_style():
    plt.rcParams.update({
        "figure.facecolor": BG, "savefig.facecolor": BG, "axes.facecolor": CARD,
        "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "axes.titlecolor": INK,
        "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
        "grid.color": GRID, "font.family": "DejaVu Sans", "font.size": 11,
        "axes.spines.top": False, "axes.spines.right": False,
        "svg.fonttype": "none", "savefig.dpi": 140,
    })

def annotate_header(fig, kicker, title, subtitle):
    fig.text(.045, .963, kicker, fontsize=10, weight="bold", color=COLORS["COD"])
    fig.text(.045, .915, title, fontsize=24, weight="bold", color=INK)
    fig.text(.045, .872, subtitle, color=MUTED, fontsize=11)

def add_source(fig):
    fig.text(.045, .035, "Source : FMI, World Economic Outlook (octobre 2026), DataMapper • Sélection 2015–2024 ; calculs de l’auteur.", color=MUTED, fontsize=8)
    fig.text(.955, .035, "DATA ANALYTICS STUDIO", color=COLORS["COD"], ha="right", fontsize=8, weight="bold")

def save(fig, out: Path, stem: str):
    fig.savefig(out / (stem + ".png"), dpi=140)
    fig.savefig(out / (stem + ".svg"))
    plt.close(fig)

def charts(data: pd.DataFrame, latest: pd.DataFrame, dest: Path):
    prepare_style()
    dest.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(1, 3, figsize=(14.8, 7.3))
    fig.subplots_adjust(left=.06, right=.975, bottom=.20, top=.785, wspace=.34)
    annotate_header(fig, "01  /  ÉCONOMIE APPLIQUÉE  /  PYTHON", 
                    "Dette, solde budgétaire et inflation",
                    "RDC et trois économies de comparaison • 2015–2024 • Données historiques WEO, sans projection")
    short = ["Dette brute (% PIB)", "Solde net prêt/emprunt (% PIB)", "Inflation moyenne (%)"]
    for ax, field, title in zip(axes, FIELDS, short):
        for iso in COUNTRIES:
            sub = data.loc[data["iso3"].eq(iso)]
            ax.plot(sub["year"], sub[field], color=COLORS[iso], ls=LINESTYLES[iso],
                    lw=2.9 if iso=="COD" else 1.8, marker="o" if iso=="COD" else None,
                    ms=4, label=COUNTRY_FR[iso], zorder=4 if iso=="COD" else 3)
        if field == "net_lending_pct_gdp":
            ax.axhline(0, color=MUTED, lw=1.1)
            ax.set_ylim(top=1)
        else:
            ax.set_ylim(bottom=0)
        ax.set_title(title, loc="left", size=12, weight="bold", pad=13)
        ax.set_xticks([2015, 2018, 2021, 2024]); ax.grid(axis="y", alpha=.7)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=6))
        ax.set_xlim(2014.7, 2024.3)
    handles = [Line2D([0],[0], color=COLORS[c], lw=2.8, ls=LINESTYLES[c], label=COUNTRY_FR[c]) for c in COUNTRIES]
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5,.096), ncol=4, frameon=False, fontsize=11)
    add_source(fig); save(fig, dest, "fiscal-trends")

    # Same-year bar profiles on separate scales. Avoid ordinal rankings on arbitrary composites.
    fig, axes = plt.subplots(1, 3, figsize=(14.8, 7.3))
    fig.subplots_adjust(left=.10, right=.96, bottom=.18, top=.77, wspace=.42)
    annotate_header(fig, "02  /  LECTURE COMPARÉE  /  2024",
                    "Un seul ratio ne résume pas la situation",
                    "Même année • Trois dimensions complémentaires • Pas de classement de risque ni seuil réglementaire")
    ordered = latest.set_index("iso3").loc[COUNTRIES]
    yy=np.arange(len(COUNTRIES))
    for ax, field, title in zip(axes, FIELDS, short):
        vals=ordered[field].to_numpy()
        bars=ax.barh(yy, vals, color=[COLORS[c] for c in COUNTRIES], height=.58, zorder=3)
        ax.set_yticks(yy, [COUNTRY_FR[c] for c in COUNTRIES]); ax.invert_yaxis()
        ax.set_title(title, loc="left", fontsize=12, weight="bold", pad=13)
        ax.axvline(0, color=MUTED, lw=1); ax.grid(axis="x", alpha=.7, zorder=0)
        if field=="net_lending_pct_gdp":
            ax.set_xlim(float(vals.min())*1.32, .5)
            for val,y in zip(vals,yy):
                ax.annotate(f"{val:.1f}".replace(".",","), (val,y), xytext=(-7,0),textcoords="offset points",ha="right",va="center",fontsize=11,weight="bold")
        else:
            ax.set_xlim(0, float(vals.max())*1.24)
            for val,y in zip(vals,yy):
                ax.annotate(f"{val:.1f}".replace(".",","), (val,y), xytext=(6,0),textcoords="offset points",ha="left",va="center",fontsize=11,weight="bold")
        ax.xaxis.set_major_locator(MaxNLocator(nbins=5))
    fig.text(.10,.11,"Lecture : dette = stock rapporté au PIB ; solde = flux budgétaire net ; inflation = variation des prix. Ne pas additionner ces mesures.",fontsize=9,color=MUTED)
    add_source(fig); save(fig,dest,"fiscal-2024-comparison")

def summarize(data: pd.DataFrame, latest: pd.DataFrame, coverage: dict, source: dict):
    drc = latest.set_index("iso3").loc["COD"]
    drc_series = data.loc[data["iso3"].eq("COD")]
    highest_inflation = drc_series.loc[drc_series["inflation_pct"].idxmax()]
    # Non-weighted reference group describes just the three selected peers.
    peers = latest[latest["iso3"] != "COD"]
    return {
        "source": source["source"],
        "source_url": source["dataset_url"],
        "retrieved_utc": source["retrieved_utc"],
        "period": [2015, 2024],
        "audit": coverage,
        "drc_2024": {field: float(drc[field]) for field in FIELDS},
        "drc_debt_2015_2024_change_pp": float(drc["debt_change_2015_2024_pp"]),
        "drc_inflation_2023_2024_change_pp": float(drc["inflation_change_2023_2024_pp"]),
        "drc_peak_inflation": {"year": int(highest_inflation["year"]), "value_pct": float(highest_inflation["inflation_pct"])},
        "peer_median_2024": {field: round(float(peers[field].median()), 3) for field in FIELDS},
        "peer_note": "Median of the three selected economies only; not regional aggregate or representative benchmark.",
        "country_comparison_2024": latest.to_dict(orient="records"),
        "limitations": [
            "WEO historical observations can include staff estimates, and are rounded and revisable.",
            "Four economies are intentionally selected for illustration, not statistical inference.",
            "Gross debt/GDP is not debt service, interest burden, or debt sustainability; GDP revisions, exchange rates, restructurings and stock-flow adjustments can change the ratio.",
            "Net lending/borrowing is a flow; it is not primary balance, and may use country-specific institutional coverage.",
            "Inflation is annual change in average CPI; it is not end-of-period inflation, poverty or household welfare.",
            "Descriptive only: no prediction, causation, rating, investment advice or IMF endorsement."
        ]
    }

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT/"data"/"weo_2015_2024.csv")
    parser.add_argument("--output", type=Path, default=ROOT)
    args=parser.parse_args()
    source=json.loads((args.input.parent/"sources.json").read_text(encoding="utf-8"))
    df, coverage=read_data(args.input)
    data, latest=derive(df)
    summary=summarize(data, latest, coverage, source)
    args.output.mkdir(parents=True, exist_ok=True)
    data.to_csv(args.output/"analysis_data.csv", index=False, float_format="%.3f")
    latest.to_csv(args.output/"comparison_2024.csv", index=False, float_format="%.3f")
    (args.output/"results.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False, allow_nan=False)+"\n", encoding="utf-8")
    charts(data, latest, args.output/"figures")
    print(json.dumps(summary["audit"],indent=2)); print(latest.to_string(index=False))
if __name__=="__main__":
    main()
