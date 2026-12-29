import unittest
from main import Parser, evaluate, truth_table


class BooleanTests(unittest.TestCase):
    def test_classification(self):
        self.assertEqual(truth_table("A or not A")[2], "tautology")
        self.assertEqual(truth_table("A and not A")[2], "contradiction")
        self.assertEqual(truth_table("A xor B")[2], "contingent")

    def test_precedence(self):
        node, _ = Parser("A or B and not C").parse()
        self.assertTrue(evaluate(node, {"A": True, "B": False, "C": True}))
        node, _ = Parser("false -> true -> false").parse()
        self.assertTrue(evaluate(node, {}))

    def test_sorted_variables_and_constant(self):
        self.assertEqual(truth_table("Z and A")[0], ["A", "Z"])
        self.assertEqual(truth_table("true")[1], [[True]])

    def test_invalid_input(self):
        for text in ["", "A B", "A and", "(A", "A)", "A + B", "or A", "not"]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                truth_table(text)
        with self.assertRaises(ValueError):
            truth_table(" or ".join(f"v{i}" for i in range(11)))


if __name__ == "__main__":
    unittest.main()
