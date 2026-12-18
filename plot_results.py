"""Сравнить методы при двух бюджетах по сводкам экспериментов."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

LABELS = {
    "repair_one": "Ремонт, одноточечный",
    "penalty_one": "Штраф, одноточечный",
    "repair_uniform": "Ремонт, равномерный",
    "random_feasible": "Случайный с ремонтом",
}


def main():
    results = Path("results")
    fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
    series = [(results, -0.13, "o", "#176d81"),
              (results / "budget_80", 0.13, "D", "#a24a19")]
    for folder, offset, marker, color in series:
        with (folder / "summary.csv").open(encoding="utf-8") as file:
            rows = {r["experiment"]: r for r in csv.DictReader(file)}
        for i, method in enumerate(LABELS):
            row = rows[method]
            low, mean, high = (float(row[k]) for k in ("worst", "mean", "best"))
            # Отрезок показывает весь диапазон результатов, маркер — среднее.
            ax.errorbar(mean, i + offset, xerr=[[mean - low], [high - mean]],
                        fmt=marker, capsize=4, color=color,
                        label=f'{row["evals"]} оценок' if i == 0 else None)
    ax.set_yticks(range(len(LABELS)), LABELS.values())
    ax.invert_yaxis()
    ax.set_xlabel("Ценность лучшего допустимого комплекта, баллы")
    ax.set_title("Рюкзак при двух бюджетах вычислений")
    ax.grid(axis="x", alpha=0.25)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.23), ncol=2)
    fig.savefig(results / "comparison.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    main()
