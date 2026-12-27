from google import genai
from dotenv import load_dotenv
from validator import validate_answer

load_dotenv()

client = genai.Client()

examples = """
Input numbers: [4, 4, 6, 8]
Answer: (4 + 8) * (6 - 4)

Input numbers: [2, 9, 10, 12]
Answer: 2 * 12 * (10 - 9)

Input numbers: [4, 9, 10, 13]
Answer: (13 - 9) * (10 - 4)

Input numbers: [1, 4, 8, 8]
Answer: (8 / 4 + 1) * 8

Input numbers: [5, 5, 5, 9]
Answer: 5 + 5 + 5 + 9
"""

def solve_io(numbers: list[int], few_shot: bool = False):
    prompt = f"""
    Use these numbers to create an expression that gives 24 as the answer.
    Use all the numbers exactly once, and only use the operations +, -, *, and /, along with parentheses.
    Don't use any other numbers or operations.
    Return only the mathematical expression.
    Do not include explanations, intermediate steps, or "= 24".
    {examples if few_shot else ""}
    Input numbers: {numbers}
    """

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt
    )

    raw_response = (response.text or "").strip()
    answer = raw_response.splitlines()[-1] if raw_response else ""

    is_correct = validate_answer(numbers, answer)

    return raw_response, answer, is_correct


if __name__ == "__main__":
    numbers = [2, 3, 4, 6]

    raw_response, answer, is_correct = solve_io(numbers)

    print("Input:", numbers)
    print("Generated answer:", answer)
    print("Correct:", is_correct)