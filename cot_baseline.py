from google import genai
from dotenv import load_dotenv
from validator import validate_answer

load_dotenv()

client = genai.Client()

examples = """
Input numbers: [4, 4, 6, 8]
Steps:
4 + 8 = 12 (left: 4 6 12)
6 - 4 = 2 (left: 2 12)
12 * 2 = 24 (left: 24)
Answer:
(4 + 8) * (6 - 4)

Input numbers: [2, 9, 10, 12]
Steps:
10 - 9 = 1 (left: 1 2 12)
2 * 12 = 24 (left: 1 24)
24 * 1 = 24 (left: 24)
Answer:
2 * 12 * (10 - 9)

Input numbers: [4, 9, 10, 13]
Steps:
13 - 9 = 4 (left: 4 4 10)
10 - 4 = 6 (left: 4 6)
4 * 6 = 24 (left: 24)
Answer:
(13 - 9) * (10 - 4)

Input numbers: [1, 4, 8, 8]
Steps:
8 / 4 = 2 (left: 1 2 8)
2 + 1 = 3 (left: 3 8)
3 * 8 = 24 (left: 24)
Answer:
(8 / 4 + 1) * 8

Input numbers: [5, 5, 5, 9]
Steps:
5 + 5 = 10 (left: 5 9 10)
10 + 5 = 15 (left: 9 15)
15 + 9 = 24 (left: 24)
Answer:
5 + 5 + 5 + 9
"""

def solve_cot(numbers: list[int]):
    prompt = f"""
    Use these numbers to create an expression that gives 24 as the answer.
    Use all the numbers exactly once, and only use the operations +, -, *, and /, along with parentheses.
    Do not use any additional input numbers or operations.

    Solve the problem in exactly three arithmetic steps.
    Show the remaining numbers after each step.
    Follow the format of the examples below.
    After the three steps, write "Answer:" followed by the final mathematical expression on a new line.
    Do not include "= 24" in the final expression.
    Do not include additional commentary.

    {examples}

    Input numbers: {numbers}
    Steps:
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
    raw_response, answer, is_correct = solve_cot(numbers)

    print("Full response:", raw_response)
    print("Final answer:", answer)
    print("Correct:", is_correct)