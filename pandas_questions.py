"""Plotting referendum results in pandas.

In short, we want to make beautiful map to report results of a referendum. In
some way, we would like to depict results with something similar to the maps
that you can find here:
https://github.com/x-datascience-datacamp/datacamp-assignment-pandas/blob/main/example_map.png

To do that, you will load the data as pandas.DataFrame, merge the info and
aggregate them by regions and finally plot them on a map using `geopandas`.
"""
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt


def load_data():
    referendum = pd.read_csv("data/referendum.csv", sep=";")
    regions = pd.read_csv("data/regions.csv")
    departments = pd.read_csv("data/departments.csv")

    return referendum, regions, departments


def merge_regions_and_departments(regions, departments):
    """Merge regions and departments in one DataFrame.

    The columns in the final DataFrame should be:
    ['code_reg', 'name_reg', 'code_dep', 'name_dep']
    """
    regions2 = (
        regions.rename(columns={"code": "code_reg", "name": "name_reg"})[
            ["code_reg", "name_reg"]
        ]
    )

    departments2 = departments.rename(columns={
        "region_code": "code_reg",
        "code": "code_dep",
        "name": "name_dep",
    })[["code_reg", "code_dep", "name_dep"]]

    merged = departments2.merge(regions2, on="code_reg", how="left")
    return merged[["code_reg", "name_reg", "code_dep", "name_dep"]]


def merge_referendum_and_areas(referendum, regions_and_departments):
    """Merge referendum and regions_and_departments in one DataFrame.

    You can drop the lines relative to DOM-TOM-COM departments, and the
    french living abroad, which all have a code that contains `Z`.

    DOM-TOM-COM departments are departements that are remote from metropolitan
    France, like Guadaloupe, Reunion, or Tahiti.
    """
    regions_and_departments2 = regions_and_departments.copy()
    regions_and_departments2["code_dep"] = (
        regions_and_departments2["code_dep"].astype(str).str.strip()
    )
    regions_and_departments2 = (
      regions_and_departments2[
           ~regions_and_departments2["code_dep"].str.contains("Z", na=False)
        ]
    )

    ref = referendum.copy()
    ref["Department code"] = ref["Department code"].astype(str).str.strip()
    ref = ref[~ref["Department code"].str.contains("Z", na=False)]

    ref["Department code"] = ref["Department code"].str.zfill(2)
    regions_and_departments2["code_dep"] = (
        regions_and_departments2["code_dep"].str.zfill(2)
    )

    merged = ref.merge(
        regions_and_departments2,
        left_on="Department code",
        right_on="code_dep",
        how="left"
    )

    return merged


def compute_referendum_result_by_regions(referendum_and_areas):
    """Return a table with the absolute count for each region.

    The return DataFrame should be indexed by `code_reg` and have columns:
    ['name_reg', 'Registered', 'Abstentions', 'Null', 'Choice A', 'Choice B']
    """
    cols = ["Registered", "Abstentions", "Null", "Choice A", "Choice B"]

    sums = referendum_and_areas.groupby("code_reg")[cols].sum()
    names = referendum_and_areas.groupby("code_reg")["name_reg"].first()

    sum_ref_result_by_region = (
        sums.join(names)
            .reset_index()
        .set_index("code_reg")
    )
    return sum_ref_result_by_region[["name_reg"] + cols]


def plot_referendum_map(referendum_result_by_regions):
    """Plot a map with the results from the referendum.

    * Load the geographic data with geopandas from `regions.geojson`.
    * Merge these info into `referendum_result_by_regions`.
    * Use the method `GeoDataFrame.plot` to display the result map. The results
      should display the rate of 'Choice A' over all expressed ballots.
    * Return a gpd.GeoDataFrame with a column 'ratio' containing the results.
    """
    gdf = gpd.read_file("data/regions.geojson")

    referendum_result_by_regions2 = referendum_result_by_regions.reset_index()

    merged_map_ref = gdf.merge(
        referendum_result_by_regions2,
        left_on="code",
        right_on="code_reg",
        how="left",
    )

    total_choices = merged_map_ref["Choice A"] + merged_map_ref["Choice B"]
    merged_map_ref["ratio"] = merged_map_ref["Choice A"] / total_choices

    merged_map_ref.plot(column="ratio", legend=True)

    return merged_map_ref


if __name__ == "__main__":

    referendum, df_reg, df_dep = load_data()
    regions_and_departments = merge_regions_and_departments(
        df_reg, df_dep
    )
    referendum_and_areas = merge_referendum_and_areas(
        referendum, regions_and_departments
    )
    referendum_results = compute_referendum_result_by_regions(
        referendum_and_areas
    )
    print(referendum_results)

    plot_referendum_map(referendum_results)
    plt.show()
