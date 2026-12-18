"""Запустить серии из конфига и записать их результаты."""
import argparse
import csv
import json
import statistics as st
from pathlib import Path
from time import perf_counter

from ga import run
from knapsack import Knapsack


def write_csv(path, rows):
    """Записать словари как строки таблицы, взяв имена колонок из первой строки."""
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def main():
    """Сравнить методы на одном рюкзаке и сохранить отдельную серию для каждого."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=Path("config.json"))
    parser.add_argument("--runs", type=int)
    parser.add_argument("--seed-base", type=int)
    parser.add_argument("--generations", type=int, help="число поколений для сравнения бюджетов")
    parser.add_argument("--out", type=Path, default=Path("results"))
    args = parser.parse_args()
    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    if args.generations is not None:
        if args.generations < 0:
            parser.error("--generations должен быть неотрицательным")
        cfg["generations"] = args.generations
    runs = cfg["runs"] if args.runs is None else args.runs
    first = cfg["seed_base"] if args.seed_base is None else args.seed_base
    if runs < 1:
        parser.error("--runs должен быть положительным")
    instance_path = args.config.parent / cfg["instance"]
    problem = Knapsack(json.loads(instance_path.read_text(encoding="utf-8")))
    args.out.mkdir(parents=True, exist_ok=True)
    summary = []
    for experiment in cfg["experiments"]:
        # Меняется способ поиска. Предметы и список seed общие для всех четырёх серий.
        rows = []
        for seed in range(first, first + runs):
            start = perf_counter()
            result = run(problem, cfg, experiment["method"], experiment["operator"], seed)
            rows.append(dict(seed=seed, **result, seconds=round(perf_counter() - start, 6)))
        name = experiment["name"]
        write_csv(args.out / f"{name}_runs.csv", rows)
        values = [r["value"] for r in rows]
        # values описывает конечные рюкзаки (по одному на запуск). Доля допустимых
        # учитывает также промежуточные попытки, даже если они проиграли отбор.
        feasible_shares = [r["feasible_evals"] / r["evals"] for r in rows]
        summary.append(dict(experiment=name, best=max(values), mean=st.mean(values),
                            median=st.median(values), std=st.pstdev(values), worst=min(values),
                            feasible_fraction=st.mean(feasible_shares),
                            evals=rows[0]["evals"], mean_seconds=st.mean(r["seconds"] for r in rows)))
    write_csv(args.out / "summary.csv", summary)


if __name__ == "__main__":
    main()
