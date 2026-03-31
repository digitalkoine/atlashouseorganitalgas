#!/usr/bin/env python3
"""
Starter script for NLP + Mapping on the Italgas rivista corpus.

Outputs:
- rivista_articles_enriched.csv
- rivista_article_place_mentions.csv
- rivista_place_frequencies.csv
- rivista_country_frequencies.csv
- rivista_place_cooccurrence_edges.csv
- rivista_places_frequency.geojson
"""

from __future__ import annotations

import json
import itertools
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip().replace("\r", " ").replace("\n", " ") for c in df.columns]
    return df


def load_corpus(corpus_dir: Path) -> pd.DataFrame:
    parts = []
    for path in sorted(corpus_dir.glob("RIG_*.csv"), key=lambda p: int(p.stem.split("_")[1])):
        df = pd.read_csv(path, sep=",", engine="python", usecols=[0, 1, 2, 3, 4], on_bad_lines="skip")
        df["source_file"] = path.name
        parts.append(df)
    corpus = pd.concat(parts, ignore_index=True)
    corpus = normalize_columns(corpus)
    corpus = corpus.rename(
        columns={
            "RIF. RIG_ARTICOLO": "rig_articolo",
            "TITOLO ARTICOLO": "titolo",
            "SOTTOTITOLO": "sottotitolo",
            "TESTO": "testo",
            "AUTORE": "autore",
        }
    )
    for col in ["rig_articolo", "titolo", "sottotitolo", "testo", "autore"]:
        corpus[col] = corpus[col].astype(object)
        corpus[col] = corpus[col].where(corpus[col].notna(), np.nan)
        corpus[col] = corpus[col].astype(str).replace({"nan": np.nan})
        corpus[col] = corpus[col].str.replace(r"\s+", " ", regex=True).str.strip()
    corpus["text_len"] = corpus["testo"].fillna("").str.len()
    corpus = corpus.sort_values(["rig_articolo", "text_len"], ascending=[True, False])
    return corpus.drop_duplicates("rig_articolo").copy()


def load_toponyms(path: Path) -> pd.DataFrame:
    topo = pd.read_csv(path, sep=",", engine="python", on_bad_lines="skip")
    topo = normalize_columns(topo)
    rename_map = {}
    for c in topo.columns:
        if c.startswith("codice identificativo"):
            rename_map[c] = "rig_articolo"
        elif c.startswith("codice scheda"):
            rename_map[c] = "codice_scheda"
        else:
            rename_map[c] = c
    topo = topo.rename(columns=rename_map)
    for col in ["rig_articolo", "codice_scheda", "luogo", "paese", "regione"]:
        topo[col] = topo[col].astype(object)
        topo[col] = topo[col].where(topo[col].notna(), np.nan)
        topo[col] = topo[col].astype(str).replace({"nan": np.nan})
        topo[col] = topo[col].str.replace(r"\s+", " ", regex=True).str.strip()
    topo["lat"] = pd.to_numeric(topo["lat"], errors="coerce")
    topo["lon"] = pd.to_numeric(topo["lon"], errors="coerce")
    topo = topo.dropna(subset=["rig_articolo", "luogo", "lat", "lon"]).copy()
    return topo


def export_geojson(place_freq: pd.DataFrame, output_path: Path) -> None:
    features = []
    for _, row in place_freq.iterrows():
        features.append(
            {
                "type": "Feature",
                "properties": {
                    "luogo": row["luogo"],
                    "paese": None if pd.isna(row["paese"]) else row["paese"],
                    "regione": None if pd.isna(row["regione"]) else row["regione"],
                    "freq_mentions": int(row["freq_mentions"]),
                },
                "geometry": {"type": "Point", "coordinates": [float(row["lon"]), float(row["lat"])]},
            }
        )
    with output_path.open("w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f, ensure_ascii=False)


def main() -> None:
    root = Path(".")
    corpus_dir = root / "corpus"
    toponyms_path = root / "gereferenced_toponyms.csv"
    output_dir = root / "outputs"
    output_dir.mkdir(exist_ok=True)

    articles = load_corpus(corpus_dir)
    topo = load_toponyms(toponyms_path)

    place_freq = (
        topo.groupby(["luogo", "lat", "lon", "paese", "regione"], dropna=False)
        .size()
        .reset_index(name="freq_mentions")
        .sort_values("freq_mentions", ascending=False)
    )
    country_freq = topo.groupby("paese").size().reset_index(name="freq_mentions").sort_values("freq_mentions", ascending=False)

    article_place_summary = topo.groupby("rig_articolo").agg(
        n_place_mentions=("luogo", "size"),
        n_unique_places=("luogo", "nunique"),
        top_places=("luogo", lambda s: "; ".join(s.value_counts().index[:10])),
        top_countries=("paese", lambda s: "; ".join(pd.Series(s.dropna()).value_counts().index[:10])),
    ).reset_index()

    articles_enriched = articles.merge(article_place_summary, on="rig_articolo", how="left")
    articles_enriched["n_place_mentions"] = articles_enriched["n_place_mentions"].fillna(0).astype(int)
    articles_enriched["n_unique_places"] = articles_enriched["n_unique_places"].fillna(0).astype(int)

    article_place_unique = topo.drop_duplicates(["rig_articolo", "luogo", "lat", "lon"]).copy()
    edge_counter: Counter[tuple[str, str]] = Counter()
    for _, grp in article_place_unique.groupby("rig_articolo"):
        places = list(grp["luogo"])
        for a, b in itertools.combinations(sorted(set(places)), 2):
            edge_counter[(a, b)] += 1

    edges = pd.DataFrame(
        [{"source": a, "target": b, "weight_articles": w} for (a, b), w in edge_counter.items()]
    ).sort_values("weight_articles", ascending=False)

    articles_enriched.to_csv(output_dir / "rivista_articles_enriched.csv", index=False)
    topo.to_csv(output_dir / "rivista_article_place_mentions.csv", index=False)
    place_freq.to_csv(output_dir / "rivista_place_frequencies.csv", index=False)
    country_freq.to_csv(output_dir / "rivista_country_frequencies.csv", index=False)
    edges.to_csv(output_dir / "rivista_place_cooccurrence_edges.csv", index=False)
    export_geojson(place_freq, output_dir / "rivista_places_frequency.geojson")

    print("Done.")
    print(f"Articles: {articles['rig_articolo'].nunique()}")
    print(f"Place mentions: {len(topo)}")
    print(f"Unique places: {topo['luogo'].nunique()}")


if __name__ == "__main__":
    main()
