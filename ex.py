from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable, List

import matplotlib.pyplot as plt
import pandas as pd
import requests
import seaborn as sns

API_URL = "https://api.rawg.io/api/games?key=a8d881fe00b74040a74b8959e7cefc54"


def fetch_games(url: str = API_URL) -> List[dict]:
    """Fetch games from RAWG and return the results list."""

    response = requests.get(url, timeout=30)
    response.raise_for_status()
    payload = response.json() or {}
    return payload.get("results", [])


def build_dataframe(games: Iterable[dict]) -> pd.DataFrame:
    """Return a clean dataframe with release year and ratings."""

    df = pd.DataFrame(games)
    if df.empty:
        return df

    cols = ["name", "released", "ratings_count"]
    missing = [col for col in cols if col not in df.columns]
    if missing:
        raise KeyError(f"Colunas ausentes no payload: {missing}")

    df_use = df[cols].copy()
    df_use["released"] = pd.to_datetime(df_use["released"], errors="coerce")
    df_use["year"] = df_use["released"].dt.year
    return df_use.dropna(subset=["year"])


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("year")["ratings_count"]
        .agg(count="count", mean="mean", median="median")
        .sort_index()
    )


def plot_scatter(df: pd.DataFrame, output: Path, top_labels: int = 10) -> Path:
    sns.set_theme(style="darkgrid")
    plt.figure(figsize=(10, 6))
    ax = sns.scatterplot(data=df, x="ratings_count", y="year")

    # Label a few of the most rated games to avoid overcrowding.
    for _, row in df.nlargest(top_labels, "ratings_count").iterrows():
        ax.text(row["ratings_count"], row["year"], row["name"], fontsize=8, alpha=0.8)

    plt.xlabel("Quantidade de avaliações")
    plt.ylabel("Ano de lançamento")
    plt.title("Avaliações vs Ano de lançamento")
    plt.tight_layout()
    output = Path(output)
    plt.savefig(output, dpi=150)
    plt.close()
    return output


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Analisa dados de jogos usando RAWG + pandas + seaborn.")
    parser.add_argument("--url", default=API_URL, help="URL da API RAWG a ser consumida")
    parser.add_argument(
        "--summary",
        default="ratings_summary.csv",
        help="Arquivo CSV de saída com o resumo por ano",
    )
    parser.add_argument(
        "--figure",
        default="automated_scatter.png",
        help="Figura PNG gerada com o scatter plot",
    )
    parser.add_argument(
        "--top-labels",
        type=int,
        default=10,
        help="Quantidade de jogos rotulados no gráfico",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    games = fetch_games(args.url)
    if not games:
        raise SystemExit("Nenhum jogo retornado pela API.")

    df = build_dataframe(games)
    if df.empty:
        raise SystemExit("DataFrame vazio após limpeza dos dados.")

    summary = summarize(df)
    summary.to_csv(args.summary)
    print("Resumo por ano:\n", summary)

    figure_path = plot_scatter(df, Path(args.figure), top_labels=args.top_labels)
    print(f"Gráfico salvo em {figure_path}")
    print(f"Resumo salvo em {args.summary}")


if __name__ == "__main__":
    main()