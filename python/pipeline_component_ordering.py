"""
pipeline_component_ordering.py
==============================

Side project completed during the STeNo-G internship: determine the correct
assembly / flow order of pipeline components from their 3D bounding boxes.

Each component ("cube") is described by its min/max extents in X, Y and Z.
Components that physically intersect are treated as adjacent in a directed
graph; a topological sort then yields a consistent ordering.

Expected Excel/CSV columns: ``Xmin, Ymin, Zmin, Xmax, Ymax, Zmax``.

Usage
-----
    python pipeline_component_ordering.py components.xlsx --sheet Sheet1
    python pipeline_component_ordering.py components.csv
"""

import argparse

import pandas as pd


def check_cube_intersection(cube1: pd.Series, cube2: pd.Series) -> bool:
    """Return True if two axis-aligned bounding boxes overlap in 3D."""
    return (
        cube1["Xmin"] <= cube2["Xmax"] and cube1["Xmax"] >= cube2["Xmin"]
        and cube1["Ymin"] <= cube2["Ymax"] and cube1["Ymax"] >= cube2["Ymin"]
        and cube1["Zmin"] <= cube2["Zmax"] and cube1["Zmax"] >= cube2["Zmin"]
    )


def order_components(df: pd.DataFrame) -> list[int]:
    """Build an intersection graph and return component indices in order."""
    # Centres are handy for inspection / tie-breaking.
    df = df.copy()
    df["Xcenter"] = (df["Xmin"] + df["Xmax"]) / 2
    df["Ycenter"] = (df["Ymin"] + df["Ymax"]) / 2
    df["Zcenter"] = (df["Zmin"] + df["Zmax"]) / 2

    # Directed graph: edge i -> j when cube i intersects cube j.
    graph: dict[int, list[int]] = {}
    for i, cube1 in df.iterrows():
        graph[i] = []
        for j, cube2 in df.iterrows():
            if i != j and check_cube_intersection(cube1, cube2):
                graph[i].append(j)

    # Depth-first topological sort.
    visited: set[int] = set()
    order: list[int] = []

    def topological_sort(node: int) -> None:
        visited.add(node)
        for neighbor in graph[node]:
            if neighbor not in visited:
                topological_sort(neighbor)
        order.append(node)

    for node in graph:
        if node not in visited:
            topological_sort(node)

    order.reverse()
    return order


def load_table(path: str, sheet: str | None) -> pd.DataFrame:
    if path.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(path, sheet_name=sheet or 0)
    return pd.read_csv(path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Order pipeline components by 3D intersection.")
    parser.add_argument("table", help="Path to an .xlsx or .csv of cube extents.")
    parser.add_argument("--sheet", default=None, help="Sheet name (Excel only).")
    args = parser.parse_args()

    df = load_table(args.table, args.sheet)
    order = order_components(df)

    for rank, idx in enumerate(order, start=1):
        cube = df.iloc[idx]
        print(f"#{rank}  Cube {idx + 1}")
        print(f"     min=({cube['Xmin']}, {cube['Ymin']}, {cube['Zmin']})")
        print(f"     max=({cube['Xmax']}, {cube['Ymax']}, {cube['Zmax']})")


if __name__ == "__main__":
    main()
