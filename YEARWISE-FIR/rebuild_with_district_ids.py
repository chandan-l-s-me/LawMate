"""One-off rebuild with district-qualified FIR ids.

FIR ids used to be station name + crime number, which repeat across districts:
Ballari and Belagavi City both have an "APMC Yard PS" that registered crime
0002/2023. Consolidating by that id merged 42 pairs of different FIRs into one record
(the first FIR's district and date, the union of both FIRs' sections), and the
retrieval dataset then attached that merged record to both narratives.

This script re-keys the existing per-PDF extraction with `qualified_fir_id` and
rebuilds everything downstream of it:

  YEARWISE-FIR/ALL_FIR_COMBINED.csv / _SPLIT.csv   ids only; every extracted value is kept
  YEARWISE-FIR/ALL_FIR_COMBINED_CONSOLIDATED.csv   one row per FIR, never merging two FIRs
  fir_retrieval/fir_retrieval/raw/Fir_dataset_complete.csv
      each narrative joined to its own PDF's record, one row per FIR

(and the .xlsx copies of the three YEARWISE-FIR files).

It reads the originals from backup_station_ids/ folders, made on the first run, so it
can be run again. The PDFs are not re-extracted: the extractor has changed since these
files were made, and it no longer recovers addresses.

    python rebuild_with_district_ids.py [--dry-run]
"""
from __future__ import annotations

import argparse
import difflib
import shutil
from pathlib import Path

import pandas as pd

from extract_acts_sections import consolidate_split_rows, qualified_fir_id

HERE = Path(__file__).resolve().parent
RAW = HERE.parent / "fir_retrieval" / "fir_retrieval" / "raw"
BACKUP = "backup_station_ids"
TABLES = ["ALL_FIR_COMBINED", "ALL_FIR_COMBINED_SPLIT", "ALL_FIR_COMBINED_CONSOLIDATED"]
DATASET = "Fir_dataset_complete.csv"


def original(folder: Path, name: str) -> pd.DataFrame:
    """The file as it was before the first rebuild, backed up on first use."""
    backup = folder / BACKUP / name
    if not backup.exists():
        backup.parent.mkdir(exist_ok=True)
        shutil.copy2(folder / name, backup)
        xlsx = (folder / name).with_suffix(".xlsx")
        if xlsx.exists():
            shutil.copy2(xlsx, backup.with_suffix(".xlsx"))
    return pd.read_csv(backup, keep_default_na=False, dtype=str)


def rekey(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["fir_id"] = [qualified_fir_id(d, f) for d, f in zip(df["district"], df["fir_id"])]
    return out


def normalise(text: str) -> str:
    return " ".join(str(text).split())


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dry-run", action="store_true", help="report what would change, write nothing")
    args = ap.parse_args()

    combined = original(HERE, "ALL_FIR_COMBINED.csv")
    split = original(HERE, "ALL_FIR_COMBINED_SPLIT.csv")
    old_cons = original(HERE, "ALL_FIR_COMBINED_CONSOLIDATED.csv")
    old_ds = original(RAW, DATASET)

    new_combined, new_split = rekey(combined), rekey(split)
    new_cons = pd.DataFrame(consolidate_split_rows(new_split.to_dict("records")))
    print(f"PDFs {len(combined)} | FIR ids before {combined['fir_id'].nunique()}, after {new_combined['fir_id'].nunique()}")
    print(f"consolidated rows {len(old_cons)} -> {len(new_cons)}")

    # Each narrative row names its own PDF (file_name) and that PDF's station + crime id;
    # together they identify exactly one extracted record.
    district = {(p, f): d for p, f, d in zip(combined["pdf"], combined["fir_id"], combined["district"])}
    keys = list(zip(old_ds["file_name"], old_ds["fir_id"]))
    missing = [k for k in keys if k not in district]
    if missing:
        raise SystemExit(f"{len(missing)} narrative rows match no extracted PDF, e.g. {missing[:3]}")
    new_ids = [qualified_fir_id(district[k], k[1]) for k in keys]

    # `converted` renders acts_and_sections with BNS sections translated to IPC, by a
    # step outside this repo. A corrected row takes the rendering that FIRs with the
    # very same acts string already have.
    renderings = old_ds.groupby("acts_and_sections")["converted"].unique()

    cons_by_id = new_cons.set_index("fir_id")
    meta_cols = [c for c in old_ds.columns if c in cons_by_id.columns]
    rows, changed = [], 0
    for (_, old), fid in zip(old_ds.iterrows(), new_ids):
        rec = cons_by_id.loc[fid]
        row = old.to_dict()
        row["fir_id"] = fid
        for col in meta_cols:
            row[col] = rec[col]
        if row["acts_and_sections"] != old["acts_and_sections"]:
            changed += 1
            known = renderings.get(row["acts_and_sections"])
            if known is not None and len(known) == 1:
                row["converted"] = known[0]
            elif "NYAYA" not in row["acts_and_sections"].upper():
                row["converted"] = row["acts_and_sections"]
            else:
                raise SystemExit(f"no known IPC rendering for {fid}: {row['acts_and_sections']}")
        rows.append(row)
    ds = pd.DataFrame(rows, columns=old_ds.columns)
    moved = int((ds[["district", "date", "acts_and_sections"]] != old_ds[["district", "date", "acts_and_sections"]]).any(axis=1).sum())
    print(f"narrative rows whose district, date or sections were wrong: {moved} (sections changed in {changed})")

    # The same FIR saved as two PDFs leaves two rows under one id, with the same
    # narrative or the same narrative read twice by OCR. Keep the fullest reading; two
    # narratives that really differ under one id would be two FIRs, so stop instead.
    norm = ds["kannada_text"].map(normalise)
    keep, exact, near = [], 0, 0
    for fir_id, idx in ds.groupby("fir_id", sort=False).groups.items():
        idx = list(idx)
        for i in idx[1:]:
            if norm[i] == norm[idx[0]]:
                exact += 1
            elif difflib.SequenceMatcher(None, norm[idx[0]], norm[i], autojunk=False).ratio() >= 0.9:
                near += 1
            else:
                raise SystemExit(f"{fir_id}: two different narratives share one id")
        keep.append(max(idx, key=lambda i: (len(norm[i]), -i)))
    print(f"duplicates dropped: {exact} identical, {near} the same FIR read twice by OCR")
    ds = ds.loc[sorted(keep)].reset_index(drop=True)
    norm = ds["kannada_text"].map(normalise)
    cross = norm.duplicated(keep=False) & (norm != "")
    print(f"identical narratives under different ids: {int(cross.sum())} rows")
    print(f"dataset rows {len(old_ds)} -> {len(ds)}, one per FIR id: {ds['fir_id'].is_unique}")

    if args.dry_run:
        return
    for name, df in zip(TABLES, (new_combined, new_split, new_cons)):
        df.to_csv(HERE / f"{name}.csv", index=False)
        df.to_excel(HERE / f"{name}.xlsx", index=False)
    ds.to_csv(RAW / DATASET, index=False)
    print("written:", ", ".join(f"{t}.csv/.xlsx" for t in TABLES), "and", RAW / DATASET)


if __name__ == "__main__":
    main()
