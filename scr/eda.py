"""
Bird Species Observation Analysis
Exploratory Data Analysis Module

Reusable functions for biodiversity, temporal,
spatial, environmental and species-community analysis.
"""

import numpy as np
import pandas as pd


def dataset_summary(df):
    """Return a high-level summary of a bird monitoring dataset."""

    return {
        "Total_Observations": len(df),
        "Unique_Species": df["Scientific_Name"].nunique(),
        "Unique_Plots": df["Plot_Name"].nunique(),
        "Start_Year": df["Year"].min(),
        "End_Year": df["Year"].max()
    }


def species_richness(df):
    """Calculate total number of unique bird species."""

    return df["Scientific_Name"].nunique()


def top_species(df, n=10):
    """Return the most frequently observed bird species."""

    return (
        df["Common_Name"]
        .value_counts()
        .head(n)
        .reset_index()
        .rename(
            columns={
                "Common_Name": "Species",
                "count": "Observations"
            }
        )
    )


def monthly_observations(df):
    """Calculate monthly observation frequency."""

    return (
        df.groupby(
            ["Month", "Month_Name"]
        )
        .size()
        .reset_index(name="Observations")
        .sort_values("Month")
    )


def monthly_species_richness(df):
    """Calculate unique species recorded each month."""

    return (
        df.groupby(
            ["Month", "Month_Name"]
        )["Scientific_Name"]
        .nunique()
        .reset_index(name="Species_Richness")
        .sort_values("Month")
    )


def admin_unit_summary(df):
    """Summarize observations and diversity by administrative unit."""

    return (
        df.groupby("Admin_Unit_Code")
        .agg(
            Observations=("Scientific_Name", "size"),
            Species_Richness=("Scientific_Name", "nunique"),
            Unique_Plots=("Plot_Name", "nunique")
        )
        .reset_index()
        .sort_values(
            "Species_Richness",
            ascending=False
        )
    )


def calculate_diversity_metrics(
    df,
    species_column="Scientific_Name"
):
    """
    Calculate species richness, Shannon diversity,
    Simpson diversity and Pielou's evenness.
    """

    counts = df[species_column].value_counts()

    total = counts.sum()
    richness = counts.size

    proportions = counts / total

    shannon = -np.sum(
        proportions * np.log(proportions)
    )

    simpson = 1 - np.sum(
        proportions ** 2
    )

    evenness = (
        shannon / np.log(richness)
        if richness > 1
        else np.nan
    )

    return {
        "Species_Richness": richness,
        "Shannon_Index": shannon,
        "Simpson_Index": simpson,
        "Pielou_Evenness": evenness
    }


def species_overlap(
    forest_df,
    grassland_df
):
    """Calculate shared and habitat-specific species."""

    forest_species = set(
        forest_df["Scientific_Name"]
        .dropna()
        .unique()
    )

    grassland_species = set(
        grassland_df["Scientific_Name"]
        .dropna()
        .unique()
    )

    shared = forest_species & grassland_species
    forest_only = forest_species - grassland_species
    grassland_only = grassland_species - forest_species

    total_distinct = len(
        forest_species | grassland_species
    )

    jaccard = (
        len(shared) / total_distinct
        if total_distinct > 0
        else np.nan
    )

    return {
        "Shared_Species": len(shared),
        "Forest_Only": len(forest_only),
        "Grassland_Only": len(grassland_only),
        "Total_Distinct": total_distinct,
        "Jaccard_Similarity": jaccard
    }


def rank_abundance(df):
    """Create species rank-abundance data."""

    result = (
        df["Scientific_Name"]
        .value_counts()
        .reset_index()
    )

    result.columns = [
        "Species",
        "Observations"
    ]

    result["Relative_Abundance"] = (
        result["Observations"]
        / result["Observations"].sum()
        * 100
    )

    result["Rank"] = np.arange(
        1,
        len(result) + 1
    )

    return result


def environmental_summary(df):
    """Return descriptive environmental statistics."""

    return {
        "Mean_Temperature": df["Temperature"].mean(),
        "Min_Temperature": df["Temperature"].min(),
        "Max_Temperature": df["Temperature"].max(),
        "Mean_Humidity": df["Humidity"].mean(),
        "Min_Humidity": df["Humidity"].min(),
        "Max_Humidity": df["Humidity"].max()
    }


if __name__ == "__main__":

    from pathlib import Path

    project_root = Path(__file__).resolve().parent.parent

    forest_path = (
        project_root
        / "output"
        / "cleaned_data"
        / "forest_cleaned.csv"
    )

    grassland_path = (
        project_root
        / "output"
        / "cleaned_data"
        / "grassland_cleaned.csv"
    )

    forest = pd.read_csv(forest_path)
    grassland = pd.read_csv(grassland_path)

    print("\nFOREST SUMMARY")
    print(dataset_summary(forest))

    print("\nGRASSLAND SUMMARY")
    print(dataset_summary(grassland))

    print("\nSPECIES OVERLAP")
    print(species_overlap(forest, grassland))

    print("\nFOREST DIVERSITY")
    print(calculate_diversity_metrics(forest))

    print("\nGRASSLAND DIVERSITY")
    print(calculate_diversity_metrics(grassland))