"""Generate the descriptive figures and snapshot metadata for the data paper."""

import argparse
import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATABASE = ROOT / "database.db"

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--output-dir",
    type=Path,
    default=ROOT / "document",
    help="Existing directory for figures and snapshot metadata.",
)
DOCUMENT = parser.parse_args().output_dir
PAPER_VERSION = "0.1"

if not DATABASE.is_file():
    raise FileNotFoundError(f"Database not found: {DATABASE}")
if not DOCUMENT.is_dir():
    raise NotADirectoryError(f"Output directory not found: {DOCUMENT}")
database_sha256 = hashlib.sha256(DATABASE.read_bytes()).hexdigest()

with closing(sqlite3.connect(DATABASE.as_uri() + "?mode=ro", uri=True)) as connection:
    connection.execute("BEGIN")
    counts = {
        table: connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        for table in (
            "enterprises",
            "investors",
            "partnerships",
            "enterprise_metrics_history",
            "change_log",
        )
    }
    coverage = dict(
        zip(
            ("description", "country", "sector", "capitalization", "funds_raised", "revenue_millions", "main_acquisitions"),
            connection.execute(
                """SELECT
                  SUM(description IS NOT NULL AND TRIM(description) <> ''),
                  SUM(country IS NOT NULL AND TRIM(country) <> ''),
                  SUM(sector IS NOT NULL AND TRIM(sector) <> ''),
                  SUM(capitalization IS NOT NULL),
                  SUM(funds_raised IS NOT NULL),
                  SUM(revenue_millions IS NOT NULL),
                  SUM(main_acquisitions IS NOT NULL AND TRIM(main_acquisitions) <> '')
                FROM enterprises"""
            ).fetchone(),
        )
    )
    validation = dict(connection.execute(
        "SELECT is_validated, COUNT(*) FROM enterprises GROUP BY is_validated"
    ).fetchall())
    log = pd.read_sql_query(
        "SELECT enterprise_id, operation, created_at FROM change_log", connection
    )
    integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]
    foreign_key_violations = len(connection.execute("PRAGMA foreign_key_check").fetchall())
    connection.rollback()

if not counts["enterprises"]:
    raise ValueError("The enterprise table is empty; field coverage cannot be calculated.")
if log["enterprise_id"].isna().any() or log["created_at"].isna().any():
    raise ValueError("The change log has missing enterprise IDs or timestamps.")
log["day"] = pd.to_datetime(log["created_at"], utc=True, errors="raise").dt.tz_localize(None).dt.normalize()
updates = log.loc[log["operation"].eq("update")]
daily = updates.groupby("day").agg(
    field_changes=("enterprise_id", "size"), modified_enterprises=("enterprise_id", "nunique")
)
deletions = log.loc[log["operation"].eq("delete")].groupby("day").size().rename("deletions")
daily = daily.join(deletions, how="outer").fillna(0).sort_index()
if not log.empty:
    daily = daily.reindex(pd.date_range(log["day"].min(), log["day"].max(), freq="D"), fill_value=0)

figure_text = {
    "fr": {
        "coverage_labels": {
            "description": "Description",
            "country": "Pays",
            "sector": "Secteur",
            "capitalization": "Capitalisation",
            "funds_raised": "Fonds levés",
            "revenue_millions": "Chiffre d'affaires",
            "main_acquisitions": "Acquisitions",
        },
        "coverage_axis": "Fiches renseignées (%)",
        "coverage_title": "Couverture des fiches entreprises",
        "empty_log": "Aucun événement enregistré",
        "field_updates": "Modifications de champs",
        "distinct_updates": "Fiches distinctes modifiées",
        "deletions": "Suppressions de fiches",
        "log_title": "Activité du journal des entreprises",
        "count": "Nombre",
        "date": "Date (UTC)",
        "date_format": "%d/%m/%Y",
        "coverage_file": "data_paper_couverture.png",
        "log_file": "data_paper_journal.png",
    },
    "en": {
        "coverage_labels": {
            "description": "Description",
            "country": "Country",
            "sector": "Sector",
            "capitalization": "Market capitalization",
            "funds_raised": "Funds raised",
            "revenue_millions": "Revenue",
            "main_acquisitions": "Acquisitions",
        },
        "coverage_axis": "Records with data (%)",
        "coverage_title": "Enterprise record coverage",
        "empty_log": "No events recorded",
        "field_updates": "Field updates",
        "distinct_updates": "Distinct enterprises updated",
        "deletions": "Enterprise deletions",
        "log_title": "Enterprise change-log activity",
        "count": "Count",
        "date": "Date (UTC)",
        "date_format": "%Y-%m-%d",
        "coverage_file": "data_paper_coverage_en.png",
        "log_file": "data_paper_journal_en.png",
    },
}

for text in figure_text.values():
    labels = text["coverage_labels"]
    values = [coverage[key] for key in labels]
    percentages = [value * 100 / counts["enterprises"] for value in values]
    fig, ax = plt.subplots(figsize=(8, 4.7), layout="constrained")
    bars = ax.barh(list(labels.values()), percentages, color="#3574a3")
    ax.bar_label(bars, labels=[f"{value:,}".replace(",", " ") for value in values], padding=3)
    ax.set(xlabel=text["coverage_axis"], xlim=(0, 110), title=text["coverage_title"])
    ax.invert_yaxis()
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    fig.savefig(DOCUMENT / text["coverage_file"], dpi=180)
    plt.close(fig)

    fig, (ax_updates, ax_deletions) = plt.subplots(
        2, 1, figsize=(8, 5.5), sharex=True, layout="constrained"
    )
    if daily.empty:
        ax_updates.text(0.5, 0.5, text["empty_log"], ha="center", transform=ax_updates.transAxes)
    else:
        ax_updates.plot(daily.index, daily["field_changes"], label=text["field_updates"], color="#2563eb")
        ax_updates.plot(
            daily.index, daily["modified_enterprises"], label=text["distinct_updates"], color="#ea580c"
        )
        ax_deletions.plot(daily.index, daily["deletions"], label=text["deletions"], color="#dc2626")
        locator = mdates.AutoDateLocator(minticks=3, maxticks=8)
        ax_deletions.xaxis.set_major_locator(locator)
        ax_deletions.xaxis.set_major_formatter(
            mdates.DateFormatter(text["date_format"], tz=timezone.utc)
        )
        ax_deletions.tick_params(axis="x", labelrotation=25)
        ax_updates.legend()
        ax_deletions.legend()
    ax_updates.set(title=text["log_title"], ylabel=text["count"])
    ax_deletions.set(xlabel=text["date"], ylabel=text["count"])
    for ax in (ax_updates, ax_deletions):
        ax.set_ylim(bottom=0)
        ax.grid(axis="y", alpha=0.25)
    fig.savefig(DOCUMENT / text["log_file"], dpi=180)
    plt.close(fig)

snapshot = {
    "paper_version": PAPER_VERSION,
    "database_file": DATABASE.name,
    "database_sha256": database_sha256,
    "extracted_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "counts": counts,
    "enterprise_nonempty_fields": coverage,
    "enterprise_validation": validation,
    "integrity_check": integrity,
    "foreign_key_violations": foreign_key_violations,
    "change_log_events_by_operation": log["operation"].value_counts().to_dict(),
    "change_log_first_day": None if log.empty else log["day"].min().date().isoformat(),
    "change_log_last_day": None if log.empty else log["day"].max().date().isoformat(),
}
(DOCUMENT / "data_paper_snapshot.json").write_text(
    json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
)
print(json.dumps(snapshot, ensure_ascii=False, indent=2))
