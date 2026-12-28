import unittest
from fractions import Fraction
from unittest.mock import patch

import luna_tot as tot


class HybridTests(unittest.TestCase):
    @patch.object(tot, "evaluate_state", return_value=1)
    def test_width_and_no_duplicate_insertions(self, judge):
        states = [tot.create_initial_state(pair) for pair in
                  ([4, Fraction(6)], [2, 7], [2, 12])]
        chosen = tot.select_best_states(states, 2, hybrid=True)
        self.assertEqual(chosen, [states[0], states[2]])
        judge.assert_not_called()

    def check_search(self, hybrid):
        with patch.object(tot, "generate_thoughts", side_effect=[
            ["3 * 4 = 12"], ["6 * 2 = 12"], ["12 + 12 = 24"]
        ]), patch.object(tot, "evaluate_state", return_value=20) as judge:
            solution = tot.solve_tot([2, 3, 4, 6], b=2, hybrid=hybrid)
            self.assertEqual(solution["numbers"], [24])
            self.assertEqual([len(call.args[0]["numbers"]) for call in judge.call_args_list],
                             [3] if hybrid else [3, 2])

    def test_hybrid(self):
        self.check_search(True)

    def test_standard(self):
        self.check_search(False)
