import random
from typing import Dict, List


def level_one() -> Dict[str, int]:
    """Level 1: addition and subtraction within 1-10, no negative answers."""
    while True:
        a, b = random.randint(1, 10), random.randint(1, 10)
        op = random.choice(["+", "-"])
        if op == "-":
            if a < b:
                a, b = b, a
            answer = a - b
        else:
            answer = a + b
        if answer >= 0:
            expression = f"{a} {op} {b}"
            return {"expression": expression, "answer": answer}


def level_two() -> Dict[str, int]:
    """Level 2: two-digit addition and subtraction, results within 0-100."""
    while True:
        a, b = random.randint(10, 99), random.randint(10, 99)
        op = random.choice(["+", "-"])
        if op == "+":
            if a + b > 100:
                # reduce b to keep within bounds
                b = random.randint(10, max(10, 100 - a))
            answer = a + b
        else:
            if b > a:
                a, b = b, a
            answer = a - b
        if 0 <= answer <= 100:
            expression = f"{a} {op} {b}"
            return {"expression": expression, "answer": answer}


def level_three() -> Dict[str, int]:
    """Level 3: multiplication and integer division with factors 2-9."""
    op = random.choice(["×", "÷"])
    if op == "×":
        a, b = random.randint(2, 9), random.randint(2, 9)
        expression = f"{a} × {b}"
        answer = a * b
    else:
        divisor = random.randint(2, 9)
        quotient = random.randint(2, 9)
        dividend = divisor * quotient
        expression = f"{dividend} ÷ {divisor}"
        answer = quotient
    return {"expression": expression, "answer": answer}


def _choose_divisor(value: int) -> int:
    """Pick a divisor of value greater than 1, fallback to 1 if prime."""
    divisors = [d for d in range(2, min(value, 12)) if value % d == 0]
    return random.choice(divisors) if divisors else 1


def _wrap_in_parens(expr_parts: List[str]) -> List[str]:
    """Wrap expression in parentheses for correct order of operations."""
    return ["("] + expr_parts + [")"]


def level_four() -> Dict[str, int]:
    """Level 4: 2-3 operations with +, -, ×, ÷ ensuring integer non-negative.
    Parentheses are added so the expression matches left-to-right evaluation
    (no ambiguity for 3–4 grade: e.g. (5 + 3) × 2 instead of 5 + 3 × 2)."""
    for _ in range(50):  # safety limit to avoid infinite loops
        steps = random.choice([2, 3])  # number of operations
        numbers = [random.randint(5, 99) for _ in range(steps + 1)]
        ops = [random.choice(["+", "-", "×", "÷"]) for _ in range(steps)]

        current = numbers[0]
        expr_parts = [str(numbers[0])]
        prev_op_low = False  # previous op was + or -

        valid = True
        for idx, op in enumerate(ops):
            n = numbers[idx + 1]
            if op == "+":
                current += n
                expr_parts.extend([" + ", str(n)])
                prev_op_low = True
            elif op == "-":
                if n > current:
                    n = random.randint(0, current)
                current -= n
                expr_parts.extend([" - ", str(n)])
                prev_op_low = True
            elif op == "×":
                if prev_op_low:
                    expr_parts = _wrap_in_parens(expr_parts)
                current *= n
                expr_parts.extend([" × ", str(n)])
                prev_op_low = False
            else:  # division
                if prev_op_low:
                    expr_parts = _wrap_in_parens(expr_parts)
                if current == 0:
                    valid = False
                    break
                divisor = _choose_divisor(current)
                if divisor == 1:
                    valid = False
                    break
                current //= divisor
                expr_parts.extend([" ÷ ", str(divisor)])
                prev_op_low = False
        if valid and current >= 0:
            expression = "".join(expr_parts)
            return {"expression": expression, "answer": int(current)}

    # Fallback to level three if generation fails
    return level_three()


def generate_task(level: int) -> Dict[str, int]:
    if level == 1:
        return level_one()
    if level == 2:
        return level_two()
    if level == 3:
        return level_three()
    if level == 4:
        return level_four()
    raise ValueError("Уровень должен быть от 1 до 4")


def generate_set(level: int, count: int = 10) -> List[Dict[str, int]]:
    return [generate_task(level) for _ in range(count)]
