# Aether Dependency Weight Scorer Writeup

## Objective

The objective is to predict a dependency weight for each dependency-repository pair in the Deep Funding Contest Level III dataset. Each row represents a dependency and the repository that depends on it. The model outputs a value between 0 and 1 estimating the relative contribution of that dependency to the dependent repository.

## Data Used

The model uses the provided `pairs_to_predict.csv` dataset. Each row contains:

- `dependency`: the GitHub repository of the dependency
- `repo`: the GitHub repository that depends on it

This first version intentionally avoids external API calls so the submission is reproducible and easy to run. It relies on repository slugs and dependency graph structure present in the dataset.

## Method

The model estimates dependency importance using a heuristic feature engineering pipeline. It extracts tokens from dependency and repo names, then computes features that approximate whether the dependency is likely to be central, domain-specific, generic, or development-only.

The main features are:

1. Ethereum/Web3 keyword relevance: dependencies containing terms such as `ethereum`, `evm`, `reth`, `geth`, `solidity`, `foundry`, `web3`, `alloy`, or related ecosystem terms receive higher scores.
2. Cryptography and zero-knowledge relevance: dependencies containing terms such as `bls`, `kzg`, `zk`, `snark`, `stark`, `halo2`, `plonk`, `poseidon`, or `secp` receive higher scores.
3. Shared-token similarity: if the dependency and dependent repo share meaningful name tokens, the dependency is considered more likely to be project-specific or central.
4. Dependency frequency: dependencies that appear across many repos are treated as more generic and receive a modest penalty.
5. Generic utility and development-tool penalties: dependencies that look like testing, formatting, CLI, JSON, YAML, logging, terminal, linting, or mock libraries receive lower weights.

## Scoring Formula

Each dependency-repo pair receives a raw importance score:

```
raw_importance = 1.0
+ ethereum_web3_keyword_bonus
+ cryptography_keyword_bonus
+ shared_token_bonus
- dependency_frequency_penalty
- generic_utility_penalty
- dev_tool_penalty
- wrapper_penalty
```

The raw scores are then normalized within each dependent repository. This makes dependencies comparable inside the same project and prevents large dependency sets from assigning unrealistically large weights to every dependency.

The model uses a per-repo dependency budget. Repositories with more dependencies receive a larger total dependency budget, but each individual dependency usually receives a smaller share. Final weights are clamped between 0 and 1.

## Intuition

Human judges are likely to assign higher dependency weights to dependencies that implement core domain logic, cryptography, consensus, Ethereum client functionality, protocol logic, or project-specific functionality. They are likely to assign lower weights to generic utilities, test tools, formatting tools, logging libraries, or small adapters.

This model follows that intuition by rewarding domain-specific dependency signals and penalizing generic infrastructure signals.

## Limitations

This model does not inspect full GitHub repository contents, commit history, package manifests, or actual import graphs. Some dependency names may be ambiguous, and a dependency can be critical even if its name looks generic. Conversely, a dependency can contain a domain keyword but still be lightly used. Future versions could improve the model by using GitHub metadata, dependency manifests, code import frequency, README content, package registry metadata, and graph centrality across the full dependency network.

## Reproducibility

The model can be run locally with Python and the provided CSV. It produces a submission file with exactly three columns:

```
dependency,repo,weight
```
