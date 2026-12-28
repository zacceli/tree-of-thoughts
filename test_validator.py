import unittest

from validator import validate_answer


class TestValidator(unittest.TestCase):
    def test_expressions(self):
        puzzle = [2, 3, 4, 6]
        cases = [
            (puzzle, "(6 + 4 - 2) * 3", True),
            (puzzle, "6 * 4", False),
            (puzzle, "6 * 4 + 2 - 2", False),
            (puzzle, "(6 - 2) * (3 + 4)", False),
            ([3, 3, 8, 8], "8/(3-8/3)", True),
            ([4, 9, 10, 13], "(13-9)*(10-4)", True),
            ([2, 3, 4, 4], "2**3 * (4 - 4)", False),
            ([2, 3, 4, 4], "2*3/(4-4)", False),
            (puzzle, "(6+4-2)*3)", False),
        ]
        for numbers, expression, expected in cases:
            with self.subTest(expression=expression):
                self.assertIs(validate_answer(numbers, expression), expected)
