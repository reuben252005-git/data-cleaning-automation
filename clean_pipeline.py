"""
Data Cleaning & Reporting Automation Pipeline
-----------------------------------------------
A reusable pipeline that ingests a raw CSV, automatically detects and fixes
common data quality issues (duplicates, missing values, inconsistent text
formatting, invalid values), and logs every change it makes so the cleaning
process is fully auditable.

Usage:
    python clean_pipeline.py raw_sales_data.csv cleaned_sales_data.csv
"""

import pandas as pd
import numpy as np
import json
import re
import sys
from datetime import datetime


class DataCleaningPipeline:
    def __init__(self, df, config=None):
        self.df = df.copy()
        self.original_shape = df.shape
        self.log = []
        self.config = config or {}

    def _record(self, step, detail):
        self.log.append({"step": step, "detail": detail, "timestamp": datetime.now().isoformat(timespec="seconds")})

    # ---------- 1. Standardize text columns ----------
    def standardize_text_columns(self, columns):
        for col in columns:
            if col not in self.df.columns:
                continue
            before_unique = self.df[col].nunique(dropna=True)
            self.df[col] = self.df[col].apply(
                lambda x: x.strip().title() if isinstance(x, str) else x
            )
            after_unique = self.df[col].nunique(dropna=True)
            self._record(
                "standardize_text",
                f"Column '{col}': normalized casing/whitespace, reduced {before_unique} -> {after_unique} distinct values"
            )
        return self

    # ---------- 2. Parse inconsistent dates ----------
    def standardize_dates(self, column, output_format="%Y-%m-%d"):
        if column not in self.df.columns:
            return self
        parsed = pd.to_datetime(self.df[column], errors="coerce", format="mixed")
        n_failed = parsed.isna().sum() - self.df[column].isna().sum()
        self.df[column] = parsed.dt.strftime(output_format)
        self._record("standardize_dates", f"Column '{column}': parsed mixed date formats into {output_format}; {n_failed} unparseable values set to null")
        return self

    # ---------- 3. Remove duplicate rows ----------
    def remove_duplicates(self, subset=None):
        before = len(self.df)
        self.df = self.df.drop_duplicates(subset=subset, keep="first").reset_index(drop=True)
        removed = before - len(self.df)
        self._record("remove_duplicates", f"Removed {removed} exact duplicate rows (subset={subset or 'all columns'})")
        return self

    # ---------- 4. Handle missing values ----------
    def handle_missing(self, strategy_map):
        """strategy_map: {column: ('drop'|'mean'|'median'|'mode'|'constant', value_if_constant)}"""
        for col, strategy in strategy_map.items():
            if col not in self.df.columns:
                continue
            n_missing = self.df[col].isna().sum()
            if n_missing == 0:
                continue
            kind = strategy[0] if isinstance(strategy, tuple) else strategy
            if kind == "drop":
                self.df = self.df.dropna(subset=[col]).reset_index(drop=True)
                self._record("handle_missing", f"Column '{col}': dropped {n_missing} rows with missing values")
            elif kind == "mean":
                fill_val = round(self.df[col].mean(), 2)
                self.df[col] = self.df[col].fillna(fill_val)
                self._record("handle_missing", f"Column '{col}': filled {n_missing} missing values with mean ({fill_val})")
            elif kind == "median":
                fill_val = self.df[col].median()
                self.df[col] = self.df[col].fillna(fill_val)
                self._record("handle_missing", f"Column '{col}': filled {n_missing} missing values with median ({fill_val})")
            elif kind == "mode":
                fill_val = self.df[col].mode().iloc[0]
                self.df[col] = self.df[col].fillna(fill_val)
                self._record("handle_missing", f"Column '{col}': filled {n_missing} missing values with mode ('{fill_val}')")
            elif kind == "constant":
                fill_val = strategy[1]
                self.df[col] = self.df[col].fillna(fill_val)
                self._record("handle_missing", f"Column '{col}': filled {n_missing} missing values with constant ('{fill_val}')")
        return self

    # ---------- 5. Validate and fix invalid values ----------
    def clip_range(self, column, min_val=None, max_val=None):
        if column not in self.df.columns:
            return self
        mask = pd.Series(False, index=self.df.index)
        if min_val is not None:
            mask |= self.df[column] < min_val
        if max_val is not None:
            mask |= self.df[column] > max_val
        n_invalid = mask.sum()
        if n_invalid > 0:
            self.df.loc[mask, column] = np.nan
            self._record("clip_range", f"Column '{column}': flagged {n_invalid} out-of-range values (outside [{min_val},{max_val}]) as null for re-imputation")
        return self

    # ---------- 6. Validate emails ----------
    def validate_emails(self, column):
        if column not in self.df.columns:
            return self
        pattern = re.compile(r"^[^@\s]+@[^@\s]+\.[a-zA-Z]{2,}$")
        mask = self.df[column].apply(lambda x: isinstance(x, str) and not pattern.match(x))
        n_invalid = mask.sum()
        if n_invalid > 0:
            self.df.loc[mask, column] = np.nan
            self._record("validate_emails", f"Column '{column}': flagged {n_invalid} malformed email addresses as null")
        return self

    # ---------- 7. Deduplicate near-identical customer names (fuzzy on normalized name) ----------
    def flag_normalized_duplicates(self, column):
        if column not in self.df.columns:
            return self
        normalized = self.df[column].astype(str).str.strip().str.lower()
        dup_count = normalized.duplicated(keep=False).sum()
        self._record("flag_normalized_duplicates", f"Column '{column}': {dup_count} rows share a normalized name with at least one other row (informational; not removed since repeat customers are valid)")
        return self

    # ---------- Run summary ----------
    def summary(self):
        return {
            "original_rows": self.original_shape[0],
            "original_columns": self.original_shape[1],
            "final_rows": len(self.df),
            "final_columns": self.df.shape[1],
            "rows_removed": self.original_shape[0] - len(self.df),
            "cleaning_steps": len(self.log),
        }

    def get_log_df(self):
        return pd.DataFrame(self.log)


def run_pipeline(input_path, output_path, log_path="cleaning_log.json", summary_path="cleaning_summary.json"):
    df = pd.read_csv(input_path)

    pipeline = DataCleaningPipeline(df)
    (pipeline
        .remove_duplicates()
        .standardize_text_columns(["CustomerName", "Region", "Channel", "Category"])
        .standardize_dates("OrderDate")
        .clip_range("Quantity", min_val=0, max_val=None)
        .clip_range("Age", min_val=0, max_val=120)
        .validate_emails("Email")
        .flag_normalized_duplicates("CustomerName")
        .handle_missing({
            "Age": "median",
            "UnitPrice": "median",
            "Region": "mode",
            "Category": "mode",
            "Email": ("constant", "unknown@example.com"),
            "Phone": ("constant", "unknown"),
            "Quantity": "median",
        })
    )

    cleaned = pipeline.df
    cleaned.to_csv(output_path, index=False)

    log_df = pipeline.get_log_df()
    log_df.to_json(log_path, orient="records", indent=2)

    summary = pipeline.summary()
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)

    print(json.dumps(summary, indent=2))
    print("\nCleaning log:")
    for entry in pipeline.log:
        print(f"  [{entry['step']}] {entry['detail']}")

    return cleaned, pipeline.log, summary


if __name__ == "__main__":
    inp = sys.argv[1] if len(sys.argv) > 1 else "raw_sales_data.csv"
    out = sys.argv[2] if len(sys.argv) > 2 else "cleaned_sales_data.csv"
    run_pipeline(inp, out)
