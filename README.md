# Aether Dependency Weight Scorer

A simple heuristic model for the Deep Funding Contest Level III dataset.

## Goal

Input:

```csv
dependency,repo
```

Output:

```csv
dependency,repo,weight
```

The weight estimates how much a dependency contributes to a dependent repository.

## Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python generate_l3_submission.py
```

Output:

```text
data/output/aether-l3-dependency-weight-submission.csv
```

Upload that CSV in the contest's Submissions tab.

## Model logic

The model uses the dependency/repo pair list and scores each dependency based on:

- Ethereum/Web3 keyword relevance
- cryptography/ZK keyword relevance
- shared tokens between dependency and dependent repo
- how frequently a dependency appears across projects
- generic utility/dev-tool penalties
- per-repo normalization so weights are comparable

No external API is required for this first version.
# aether-dependency-weight-scorer
