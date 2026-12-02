"""ГА и случайный допустимый поиск при равном бюджете."""
import random


def child(left, right, operator, params, rng):
    """Собрать биты потомка из двух родительских строк и применить мутацию."""
    n = len(left)
    bits = left.copy()
    if rng.random() < params["crossover_prob"]:
        if operator == "one_point":
            # Например, при срезе 2 строки 1100 и 0011 дают 11 + 11 = 1111.
            cut = rng.randrange(1, n)
            bits[cut:] = right[cut:]
        elif operator == "uniform":
            # Для каждой позиции отдельно бросаем монету и берём бит выбранного родителя.
            bits = [a if rng.getrandbits(1) else b for a, b in zip(left, right)]
        else:
            raise ValueError(operator)
    for i in range(n):
        if rng.random() < params["bit_mutation_prob"]:
            bits[i] = 1 - bits[i]  # 0 → 1 добавляет предмет, 1 → 0 убирает
    return bits


def run(problem, params, method, operator, seed):
    """Один запуск выбранного метода. Храним тройки (оценка, биты, масса)."""
    rng = random.Random(seed)
    size = params["pop_size"]
    n = len(problem.items)
    evals = feasible = 0

    def evaluate(bits):
        """Применить выбранный способ работы с ограничениями и учесть одну оценку."""
        nonlocal evals, feasible
        if method in ("repair", "random"):
            bits = problem.repair(bits)
        score, weight, violations = problem.evaluate(bits)
        evals += 1
        feasible += int(violations == 0)  # в статистику допустимости попадает проверенная строка
        return score, bits, weight

    def random_bits():
        return [rng.getrandbits(1) for _ in range(n)]

    # Общая допустимая начальная точка гарантирует ответ и в серии со штрафом.
    best = evaluate([int(i in problem.mandatory) for i in range(n)])
    if method == "random":
        # Случайный поиск каждый раз начинает с новой строки и запоминает рекорд.
        # Один комплект уже оценён выше, поэтому остаётся budget − 1 попыток.
        budget = size + (size - 1) * params["generations"]
        for _ in range(budget - 1):
            candidate = evaluate(random_bits())
            if candidate[0] > best[0]:
                best = candidate
    else:
        population = [best] + [evaluate(random_bits()) for _ in range(size - 1)]
        best = max(population, key=lambda p: p[0])

        def parent():
            # В турнир берём случайные тройки. Победителя определяет оценка
            # (поле 0), а для скрещивания нужны только его биты (поле 1).
            pool = rng.choices(population, k=params["tournament_k"])
            return max(pool, key=lambda p: p[0])[1]

        for _ in range(params["generations"]):
            # Одно место заранее отведено лучшему рюкзаку прошлого поколения.
            children = []
            for _ in range(size - 1):
                offspring = child(parent(), parent(), operator, params, rng)
                children.append(evaluate(offspring))
            population = [best] + children
            best = max(population, key=lambda p: p[0])

    value, bits, weight = best  # Для допустимого решения score = value.
    return dict(value=value, weight=weight, bits="".join(map(str, bits)),
                feasible_evals=feasible, evals=evals)
