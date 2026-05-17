from __future__ import annotations

import argparse
from pathlib import Path
import pandas as pd

from aether_l3_model.features import build_pair_features
from aether_l3_model.scorer import score_group
from aether_l3_model.utils import normalize_repo_slug


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Level III dependency weight predictions.")
    parser.add_argument("--input", default="data/input/pairs_to_predict.csv")
    parser.add_argument("--output", default="data/output/aether-l3-dependency-weight-submission.csv")
    parser.add_argument("--debug", default="data/output/aether-l3-debug.csv")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    debug_path = Path(args.debug)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not input_path.exists():
        raise FileNotFoundError(
            f"Missing input file: {input_path}. Put pairs_to_predict.csv in data/input/ first."
        )

    df = pd.read_csv(input_path)
    required = {"dependency", "repo"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Input CSV is missing columns: {sorted(missing)}")

    rows = df[["dependency", "repo"]].dropna().to_dict("records")
    features = build_pair_features(rows)

    by_repo: dict[str, list[dict]] = {}
    for f in features:
        by_repo.setdefault(normalize_repo_slug(f["repo"]), []).append(f)

    scored_rows = []
    for repo_slug, group in by_repo.items():
        scored_rows.extend(score_group(group))

    out = pd.DataFrame(scored_rows)[["dependency", "repo", "weight"]]

    # Preserve original row order exactly.
    ordered = df[["dependency", "repo"]].merge(out, on=["dependency", "repo"], how="left")
    ordered["weight"] = ordered["weight"].fillna(0.01).clip(0, 1)
    ordered.to_csv(output_path, index=False)

    debug = pd.DataFrame(scored_rows)
    debug.to_csv(debug_path, index=False)

    print(f"Wrote {len(ordered)} predictions to {output_path}")
    print(f"Min weight: {ordered['weight'].min():.6f}")
    print(f"Max weight: {ordered['weight'].max():.6f}")
    print(f"Mean weight: {ordered['weight'].mean():.6f}")


if __name__ == "__main__":
    main()
