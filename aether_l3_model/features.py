from __future__ import annotations

from collections import Counter
from .utils import normalize_repo_slug, tokens_from_slug

CORE_ETH_KEYWORDS = {
    "ethereum", "eth", "evm", "revm", "geth", "reth", "erigon", "nethermind",
    "consensus", "beacon", "validator", "execution", "client", "solidity", "vyper",
    "foundry", "alloy", "ethers", "web3", "hardhat", "wagmi", "viem", "op", "optimism",
    "arbitrum", "starknet", "zksync", "scroll", "miden", "powdr", "tevm", "hevm",
}

CRYPTO_KEYWORDS = {
    "crypto", "cryptography", "bls", "blst", "kzg", "zk", "zkevm", "snark", "stark",
    "halo2", "arkworks", "plonky", "plonk", "poseidon", "secp", "ecdsa", "rsa",
    "hash", "merkle", "curve", "bn", "fp", "field", "proof", "prover", "verifier",
}

GENERIC_LOW_KEYWORDS = {
    "serde", "json", "yaml", "toml", "regex", "clap", "thiserror", "anyhow", "log",
    "env", "dotenv", "http", "requests", "axios", "fetch", "term", "color", "ansi",
    "rand", "time", "date", "uuid", "base64", "hex", "url", "path", "fs", "file",
    "testing", "test", "mock", "fixture", "benchmark", "lint", "eslint", "prettier",
}

DEV_TOOL_KEYWORDS = {
    "test", "testing", "mock", "fixture", "lint", "eslint", "prettier", "ci", "actions",
    "bench", "benchmark", "coverage", "doc", "docs", "example", "examples",
}

WRAPPER_LOW_KEYWORDS = {
    "bindings", "binding", "wrapper", "adapter", "interface", "sdk", "client", "api",
}


def build_pair_features(rows: list[dict]) -> list[dict]:
    dep_counts = Counter(normalize_repo_slug(r["dependency"]) for r in rows)
    repo_counts = Counter(normalize_repo_slug(r["repo"]) for r in rows)

    features = []
    max_dep_count = max(dep_counts.values()) if dep_counts else 1

    for r in rows:
        dep = normalize_repo_slug(r["dependency"])
        repo = normalize_repo_slug(r["repo"])
        dep_tokens = tokens_from_slug(dep)
        repo_tokens = tokens_from_slug(repo)

        shared_tokens = dep_tokens.intersection(repo_tokens)
        dep_frequency = dep_counts[dep]
        repo_dep_count = repo_counts[repo]

        features.append({
            "dependency": r["dependency"],
            "repo": r["repo"],
            "dep_slug": dep,
            "repo_slug": repo,
            "dep_tokens": dep_tokens,
            "repo_tokens": repo_tokens,
            "shared_token_count": len(shared_tokens),
            "dep_frequency": dep_frequency,
            "repo_dep_count": repo_dep_count,
            "dep_frequency_ratio": dep_frequency / max_dep_count,
            "core_eth_hits": len(dep_tokens & CORE_ETH_KEYWORDS),
            "crypto_hits": len(dep_tokens & CRYPTO_KEYWORDS),
            "generic_hits": len(dep_tokens & GENERIC_LOW_KEYWORDS),
            "devtool_hits": len(dep_tokens & DEV_TOOL_KEYWORDS),
            "wrapper_hits": len(dep_tokens & WRAPPER_LOW_KEYWORDS),
        })
    return features
