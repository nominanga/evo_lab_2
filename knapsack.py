"""Экземпляр рюкзака, оценка и ремонт бинарного решения."""
import json
import random
from pathlib import Path

NAMES = (
    "Аптечка", "Компас", "Тент", "Палатка", "Фонарь ручной", "Фонарь налобный",
    "Горелка газовая", "Горелка спиртовая", "Фильтр воды", "Таблетки очистки",
    "Коврик складной", "Коврик надувной", "Котелок", "Кружка", "Термос",
    "Фляга", "Карта", "Блокнот", "Карандаш", "Верёвка", "Карабин",
    "Перчатки", "Плащ", "Чехол", "Лопата", "Свисток", "Батарейки",
    "Ремнабор", "Полотенце", "Запас еды",
)


def make_instance(seed):
    """По seed задать массу и ценность каждого из 30 предметов. Один экземпляр общий для всех запусков."""
    rng = random.Random(seed)
    items = [dict(name=name, weight=rng.randint(2, 15), value=rng.randint(4, 30))
             for name in NAMES]
    return dict(seed=seed, items=items, capacity=90, mandatory=[1, 2],
                conflicts=[[3, 4], [5, 6], [7, 8], [9, 10], [11, 12]])


class Knapsack:
    """Хранит один список снаряжения и ограничения, по которым проверяется любой рюкзак."""

    def __init__(self, data):
        self.items = data["items"]
        self.capacity = data["capacity"]
        # В файле аптечка имеет номер 1, в списке Python она стоит на позиции 0.
        self.mandatory = {i - 1 for i in data["mandatory"]}
        self.conflicts = [(a - 1, b - 1) for a, b in data["conflicts"]]
        self.weights = [item["weight"] for item in self.items]
        self.values = [item["value"] for item in self.items]
        self.density = [v / w for v, w in zip(self.values, self.weights)]
        # Для ремонта заранее упорядочим необязательные предметы. Первым
        # можно убрать тот, чья потеря стоит меньше баллов на единицу массы.
        self.drop_order = sorted(set(range(len(self.items))) - self.mandatory,
                                 key=lambda i: (self.density[i], i))
        self.penalty = sum(self.values) + 1  # 517: даже все предметы вместе дают лишь 516 баллов

    def evaluate(self, bits):
        """Вернуть оценку для отбора, массу и число нарушений. Чем выше оценка, тем лучше."""
        # zip ставит рядом бит и массу (или ценность) того же предмета.
        # В сумму попадают только предметы с битом 1.
        weight = sum(w for bit, w in zip(bits, self.weights) if bit)
        value = sum(v for bit, v in zip(bits, self.values) if bit)
        excess_weight = max(0, weight - self.capacity)
        missing_required = sum(bits[i] == 0 for i in self.mandatory)
        conflicting_pairs = sum(bits[a] == 1 and bits[b] == 1 for a, b in self.conflicts)
        violations = excess_weight + missing_required + conflicting_pairs
        # Если взять только аптечку, её ценность 5, но обязательный компас
        # пропущен. При одном нарушении оценка для отбора равна 5 − 517 = −512.
        score = value - self.penalty * violations
        return score, weight, violations

    def repair(self, bits):
        """Получить допустимую копию комплекта, сохранив обязательные предметы."""
        bits = bits.copy()
        # 1. Положить всё обязательное. Теперь эти предметы учитываются в массе.
        for i in self.mandatory:
            bits[i] = 1
        # 2. Если взяты оба предмета пары, оставить обязательный или более выгодный.
        for a, b in self.conflicts:
            if bits[a] and bits[b]:
                if a in self.mandatory:
                    drop = b
                elif b in self.mandatory:
                    drop = a
                else:
                    drop = min((a, b), key=lambda i: (self.density[i], i))
                bits[drop] = 0
        # 3. После устранения конфликтов пересчитать массу и снять оставшийся перегруз.
        weight = sum(w for bit, w in zip(bits, self.weights) if bit)
        for i in self.drop_order:
            if weight <= self.capacity:
                break
            if bits[i]:
                bits[i] = 0
                weight -= self.weights[i]
        return bits


if __name__ == "__main__":
    data = make_instance(203)
    Path(__file__).with_name("items.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
