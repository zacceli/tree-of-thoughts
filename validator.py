"""Check a proposed Game of 24 expression without running arbitrary code."""
import re
import ast
from fractions import Fraction

def evaluate_node(node):

    if isinstance(node, ast.Constant):
        return Fraction(node.value)
    elif isinstance(node, ast.BinOp):
        left = evaluate_node(node.left)
        right = evaluate_node(node.right)

        if isinstance(node.op, ast.Add):
            return left + right
        elif isinstance(node.op, ast.Sub):
            return left - right
        elif isinstance(node.op, ast.Mult):
            return left * right
        elif isinstance(node.op, ast.Div):
            if right == 0:
                raise ValueError("Division by zero")
            return left / right

def validate_answer(numbers: list[int], expression: str) -> bool:
    """Return True only for a legal expression that uses the inputs and makes 24."""
    # First milestone: compare the integers in the expression with the inputs.

    extracted_numbers = re.findall(r"\d+", expression)
    extracted_numbers = [int(number) for number in extracted_numbers]

    # Next: check the arithmetic syntax and compute the exact result safely.
    if sorted(extracted_numbers) != sorted(numbers):
        return False

    allowed_nodes = (
        ast.Expression,
        ast.BinOp,
        ast.Constant,
        ast.Add,
        ast.Sub,
        ast.Mult,
        ast.Div
    )
    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError: 
        return False

    for node in ast.walk(tree):
        if not isinstance(node, allowed_nodes):
            return False

    try:
        result = evaluate_node(tree.body)
        return result == 24
    except (ValueError, ZeroDivisionError):
        return False
