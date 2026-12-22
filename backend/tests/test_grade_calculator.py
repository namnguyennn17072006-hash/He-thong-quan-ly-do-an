from decimal import Decimal
import unittest

from app.core.grade_calculator import calculate_council_score, calculate_final_score, calculate_group_score


class GradeCalculatorTests(unittest.TestCase):
    def test_half_up_and_limits(self):
        for value, expected in [
            ("7.14", "7.1"), ("7.15", "7.2"), ("7.16", "7.2"),
            ("8.25", "8.3"), ("8.95", "9.0"), ("9.95", "10.0"),
            ("0.00", "0.0"), ("10.00", "10.0"), ("4.95", "5.0"), ("4.94", "4.9"),
        ]:
            with self.subTest(value=value):
                score = Decimal(value)
                self.assertEqual(calculate_final_score(score, score, score), Decimal(expected))

    def test_round_council_before_final(self):
        self.assertEqual(calculate_council_score([7.12, 7.13]), Decimal("7.13"))
        for grades in ([7.4, 7.45, 7.5], [7.44, 7.45, 7.45]):
            council = calculate_council_score(grades)
            self.assertEqual(council, Decimal("7.45"))
            self.assertEqual(calculate_final_score(7, 7, council), Decimal("7.2"))

    def test_missing_is_not_zero(self):
        self.assertIsNone(calculate_council_score([]))
        self.assertIsNone(calculate_council_score([9, None]))
        self.assertEqual(calculate_council_score([0, 10]), Decimal("5.00"))
        for scores in [(None, 8, Decimal(7)), (8, None, Decimal(7)), (8, 8, None)]:
            self.assertIsNone(calculate_final_score(*scores))

    def test_group_uses_rounded_individual_marks(self):
        self.assertIsNone(calculate_group_score([]))
        self.assertIsNone(calculate_group_score([Decimal(8), None]))
        scores = [Decimal("7.1"), Decimal("7.2"), Decimal("7.2"), Decimal("7.4")]
        self.assertEqual(calculate_group_score(scores), Decimal("7.23"))
