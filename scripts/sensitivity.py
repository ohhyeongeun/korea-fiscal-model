"""부채비율 안정화에 필요한 기초재정수지 민감도 (Apache-2.0).

pb* = ((r - g) / (1 + g)) * b
"""

SCENARIOS = [
    ("기준 (2025 국고채 10년물)", 0.0289, 0.040, 0.483),
    ("중립 (r = g)", 0.035, 0.035, 0.483),
    ("고금리·저성장 스트레스", 0.045, 0.030, 0.483),
    ("고부채(b=60%) 스트레스", 0.045, 0.030, 0.600),
]


def stabilizing_pb(r: float, g: float, b: float) -> float:
    return (r - g) / (1 + g) * b


if __name__ == "__main__":
    for name, r, g, b in SCENARIOS:
        pb = stabilizing_pb(r, g, b) * 100
        print(f"{name}: r={r*100:.2f}% g={g*100:.2f}% b={b*100:.1f}% -> pb*={pb:+.2f}%p")
