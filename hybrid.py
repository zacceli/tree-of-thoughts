

def evaluate_two_numbers(a, b):

    operations = {
        "+": a + b,
        "-": a - b,
        "*": a * b,
    }
    if b != 0:
        operations["/"] = a / b
    if a != 0:
        operations["/ (reverse)"] = b / a
    operations["- (reverse)"] = b - a
    if 24 in operations.values():
        return 20
    return 0.001

if __name__ == "__main__":
    print(evaluate_two_numbers(4, 6))
    print(evaluate_two_numbers(12, 12))
    print(evaluate_two_numbers(6, 30))
    print(evaluate_two_numbers(2, 48))
    print(evaluate_two_numbers(2, 7))
    print(evaluate_two_numbers(6, 1.25))