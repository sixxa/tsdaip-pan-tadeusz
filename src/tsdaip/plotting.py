"""Matplotlib helpers — no seaborn dependency."""

from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def plot_frequencies(freqs: dict[str, pd.DataFrame], out_path: str | Path) -> None:
    """Grouped bar chart of each file's top words."""
    if not freqs:
        return
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(
        len(freqs), 1, figsize=(10, 3.5 * len(freqs)), squeeze=False
    )
    for ax, (path, frame) in zip(axes[:, 0], freqs.items()):
        if frame.empty:
            ax.set_title(f"{Path(path).name} — no tokens")
            continue
        ax.bar(frame["word"], frame["count"])
        ax.set_title(Path(path).name)
        ax.set_ylabel("count")
        ax.tick_params(axis="x", rotation=60)
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)


def plot_similarity_matrix(matrix: pd.DataFrame, out_path: str | Path) -> None:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    labels = [Path(p).name for p in matrix.columns]
    fig, ax = plt.subplots(figsize=(1.5 + len(labels), 1.5 + len(labels)))
    im = ax.imshow(matrix.values, cmap="viridis", vmin=0, vmax=100)
    ax.set_xticks(range(len(labels)))
    ax.set_yticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=45, ha="right")
    ax.set_yticklabels(labels)
    for i in range(len(labels)):
        for j in range(len(labels)):
            ax.text(j, i, f"{matrix.iloc[i, j]:.1f}", ha="center", va="center",
                    color="white" if matrix.iloc[i, j] < 50 else "black", fontsize=8)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    ax.set_title("Pairwise similarity (0..100)")
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)


def plot_one_vs_rest(
    matrix: pd.DataFrame, reference: str, out_path: str | Path
) -> None:
    """Bar chart of the reference file's similarity to every other file."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    others = [c for c in matrix.columns if c != reference]
    if not others:
        return
    scores = [matrix.loc[reference, other] for other in others]
    labels = [Path(other).name for other in others]
    fig, ax = plt.subplots(figsize=(max(4, 1.2 * len(others)), 4))
    ax.bar(labels, scores)
    ax.set_ylim(0, 100)
    ax.set_ylabel("similarity (0..100)")
    ax.set_title(f"{Path(reference).name}  vs.  others")
    ax.tick_params(axis="x", rotation=30)
    for i, score in enumerate(scores):
        ax.text(i, score + 1, f"{score:.1f}", ha="center", fontsize=9)
    fig.tight_layout()
    fig.savefig(out_path, dpi=120)
    plt.close(fig)
