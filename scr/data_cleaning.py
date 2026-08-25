"""
Bird Species Monitoring Analysis
Data Cleaning Module

This module contains reusable functions for loading, combining,
cleaning, and preparing Forest and Grassland monitoring datasets.
"""

from pathlib import Path
import pandas as pd


def load_excel_dataset(file_path):
    """Load and combine all non-empty worksheets from an Excel file."""

    sheets = pd.read_excel(file_path, sheet_name=None)

    valid_sheets = [
        df for df in sheets.values()
        if not df.empty
    ]

    if not valid_sheets:
        raise ValueError(f"No valid worksheets found in {file_path}")

    return pd.concat(valid_sheets, ignore_index=True)


def clean_dataset(df):
    """Apply core cleaning and preprocessing operations."""

    df = df.copy()

    # Remove duplicate observations
    df = df.drop_duplicates()

    # Convert Date column
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(
            df["Date"],
            errors="coerce"
        )

        df["Year"] = df["Date"].dt.year
        df["Month"] = df["Date"].dt.month
        df["Month_Name"] = df["Date"].dt.month_name()

    # Handle missing sex classifications
    if "Sex" in df.columns:
        df["Sex"] = df["Sex"].fillna("Unknown")

    # Standardize selected categorical columns
    categorical_columns = [
        "Sex",
        "Sky",
        "Wind",
        "ID_Method",
        "Distance"
    ]

    for column in categorical_columns:
        if column in df.columns:
            df[column] = (
                df[column]
                .astype("string")
                .str.strip()
            )

    return df


def save_clean_dataset(df, output_path):
    """Save a cleaned dataset to CSV."""

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        output_path,
        index=False
    )


if __name__ == "__main__":

    project_root = Path(__file__).resolve().parent.parent

    forest_path = (
        project_root
        / "data"
        / "Bird_Monitoring_Data_FOREST.XLSX"
    )

    grassland_path = (
        project_root
        / "data"
        / "Bird_Monitoring_Data_GRASSLAND.XLSX"
    )

    output_dir = (
        project_root
        / "output"
        / "cleaned_data"
    )

    print("Loading datasets...")

    forest_df = load_excel_dataset(forest_path)
    grassland_df = load_excel_dataset(grassland_path)

    print("Cleaning datasets...")

    forest_clean = clean_dataset(forest_df)
    grassland_clean = clean_dataset(grassland_df)

    save_clean_dataset(
        forest_clean,
        output_dir / "forest_cleaned.csv"
    )

    save_clean_dataset(
        grassland_clean,
        output_dir / "grassland_cleaned.csv"
    )

    print("\nData cleaning completed successfully.")
    print("Forest shape:", forest_clean.shape)
    print("Grassland shape:", grassland_clean.shape)
    print("Saved at:", output_dir)