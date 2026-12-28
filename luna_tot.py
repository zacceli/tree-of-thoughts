from luna_client import generate
from dotenv import load_dotenv
from fractions import Fraction
from validator import validate_answer
from hybrid import evaluate_two_numbers

load_dotenv()


def create_initial_state(numbers: list[int]):

    expressions = [str(number) for number in numbers]
    return {
        "numbers": numbers,
        "expressions": expressions,
        "steps": [],
        "score": 0,
    }

def generate_thoughts(state):

    available_numbers = " ".join(str(n) for n in state["numbers"])
    prompt = f"""Game of 24. Available values: {available_numbers}
Aim to reach exactly 24 using each available value once in the eventual solution.
Propose up to five distinct independent first moves. Prefer moves that leave a way to reach 24.
Use exactly two available entries per move. Never reuse a result across lines.
With only two entries, put a move making 24 first if possible. Try both orders for subtraction and division.
Use + - * / only. No division by zero. Use exact fractions like 3/2 without spaces inside them.
Return only equations, one per line, with spaces as in a + b = c. No labels or explanations."""

    response = generate(prompt, proposal=True)
    return response.strip().splitlines()

def parse_thought(thought):
    parts = thought.split()
    if len(parts) != 5:
        return None
    if parts[1] not in ("+", "-", "*", "/"):
        return None
    if parts[3] != "=":
        return None
    try:
        return (Fraction(parts[0]), parts[1], Fraction(parts[2]), Fraction(parts[4]))
    except (ValueError, ZeroDivisionError):
        return None

def apply_thought(state, thought):
    parsed = parse_thought(thought)
    if not parsed:
        return None

    a, operator, b, result = parsed

    # Copy numbers and expressions
    new_numbers = state["numbers"].copy()
    new_expressions = state["expressions"].copy()
    # Check and remove operand a
    if a in new_numbers:
        index_a = new_numbers.index(a)
        new_numbers.pop(index_a)
        expr_a = new_expressions.pop(index_a)
    else:
        return None
    
    # Check and remove operand b
    if b in new_numbers:
        index_b = new_numbers.index(b)
        new_numbers.pop(index_b)
        expr_b = new_expressions.pop(index_b)
    else:
        return None
    # Save its corresponding expression
    new_expressions.append(f"({expr_a} {operator} {expr_b})")

    # Calculate the actual arithmetic result
    if operator == "+":
        actual_result = a + b
    elif operator == "-":
        actual_result = a - b
    elif operator == "*":
        actual_result = a * b
    elif operator == "/":
        if b == 0:
            return None  # Reject division by zero
        actual_result = a / b
    else:
        return None  # Invalid operator

    # Append the result and combined expression
    if actual_result != result:
        return None

    new_numbers.append(actual_result)

    new_steps = state["steps"] + [thought]

    return {
        "numbers": new_numbers,
        "expressions": new_expressions,
        "steps": new_steps,
        "score": 0,
    }

def evaluate_state(state):
    numbers = state["numbers"]
    formatted = " ".join(str(n) for n in numbers)
    prompt = f"""
    You are given the following numbers: {formatted}.
    Determine if it is possible to combine these numbers using addition, subtraction, multiplication, and division to reach the target number 24.
    Use each number exactly once and do not use any additional numbers or operations.
    Return "sure" if it is possible to reach 24, "maybe" if you are not sure, or "impossible" if it is not possible.
    Do not provide any explanations or additional commentary.
    Parentheses are allowed, and intermediate results may be fractions.
    Return exactly one lowercase word: sure, maybe, or impossible.
    """
    response = generate(prompt)
    evaluation = response.strip().lower()

    scores = {
        "sure": 20,
        "maybe": 1,
        "impossible": 0.001
    }
    if evaluation not in scores:
        print(f"Unexpected evaluation: {evaluation}")

    return scores.get(evaluation, 1)

def select_best_states(candidates, b, hybrid=False):
    scored_candidates = []
    for state in candidates:
        if hybrid and len(state["numbers"]) == 2:
            left, right = state["numbers"]
            score = evaluate_two_numbers(left, right)
        else:
            score = evaluate_state(state)
        state["score"] = score
        scored_candidates.append(state)

    scored_candidates.sort(key=lambda s: s["score"], reverse=True)
    return scored_candidates[:b]

def solve_tot(numbers, b=5, hybrid=False):
    initial_state = create_initial_state(numbers)
    current_states = [initial_state]

    for depth in range(3):
        print(f"\n--- Depth {depth + 1} ---")
        candidates = []
        for state in current_states:
            thoughts = generate_thoughts(state)
            print("Current numbers:", state["numbers"])
            print("Generated thoughts:", thoughts)
            for thought in thoughts:
                new_state = apply_thought(state, thought)
                if new_state:
                    candidates.append(new_state)
                    print("Valid candidate:", new_state["numbers"])

        if not candidates:
            break

        # Check whether any candidate is a completed solution
        for state in candidates:
            if len(state["numbers"]) == 1 and state["numbers"][0] == 24:
                if validate_answer(numbers, state["expressions"][0]):
                    return state

        # Select promising states if another search level remains
        if depth < 2:
            current_states = select_best_states(candidates, b, hybrid=hybrid)
            for selected in current_states:
                print("Selected state:", selected["numbers"])
                print("Score:", selected["score"])

    return None

    
if __name__ == "__main__":
    numbers = [2, 3, 4, 6]

    solution = solve_tot(numbers, b=2)

    if solution:
        print("Solution:", solution["expressions"][0])
        print("Steps:", solution["steps"])
    else:
        print("No solution found")