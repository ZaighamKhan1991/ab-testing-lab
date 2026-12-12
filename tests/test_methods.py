import unittest
import numpy as np
from scipy import stats
from ab_testing_lab.methods import (
    adjust,
    cuped_theta,
    difference,
    required_per_arm,
    srm_pvalue,
)
from ab_testing_lab.simulation import generate


class MethodsTest(unittest.TestCase):
    def test_welch_matches_scipy(self):
        a, b = np.array([1, 2, 7, 8, 11]), np.array([0, 1, 2, 3, 5, 7])
        ours = difference(a, b)
        reference = stats.ttest_ind(a, b, equal_var=False)
        self.assertAlmostEqual(ours.pvalue, reference.pvalue, places=12)
        self.assertAlmostEqual(ours.low, reference.confidence_interval().low, places=12)
        self.assertAlmostEqual(
            ours.high, reference.confidence_interval().high, places=12
        )

    def test_hand_calculation(self):
        result = difference([2, 4, 6], [1, 2, 3])
        self.assertAlmostEqual(result.effect, 2)
        self.assertAlmostEqual(result.se, np.sqrt(5 / 3))

    def test_calibration_and_constant_shift(self):
        x = np.arange(10.0)
        theta = cuped_theta(x, 5 + 3 * x)
        self.assertAlmostEqual(theta, 3)
        np.testing.assert_allclose(adjust(5 + 3 * x, x, theta, x.mean()), 18.5)
        a = adjust(5 + 3 * x, x, theta, 0)
        b = adjust(5 + 3 * x, x, theta, 8)
        np.testing.assert_allclose(a - a.mean(), b - b.mean())

    def test_srm_and_planning(self):
        self.assertEqual(srm_pvalue(500, 1000), 1)
        self.assertLess(srm_pvalue(700, 1000), 0.001)
        self.assertEqual(required_per_arm(1, 0.1), 1570)

    def test_reject_bad_inputs(self):
        for f in [
            lambda: difference([1], [2]),
            lambda: difference([1, np.nan], [2, 3]),
            lambda: cuped_theta([1, 1], [2, 3]),
            lambda: srm_pvalue(11, 10),
            lambda: required_per_arm(1, 0),
            lambda: adjust([1, 2], [1, 2, 3], 1, 0),
        ]:
            with self.assertRaises(ValueError):
                f()

    def test_simulation_reproducible_and_logging_loss_visible(self):
        a, truth = generate(11, "logging_loss")
        b, _ = generate(11, "logging_loss")
        np.testing.assert_array_equal(a.outcome, b.outcome)
        self.assertEqual(truth, 0)
        self.assertLess(a.recorded.sum(), len(a.assigned))
        self.assertTrue(a.recorded[~a.assigned].all())

    def test_no_effect_added_to_preperiod(self):
        a, _ = generate(123, "null")
        b, _ = generate(123, "positive")
        np.testing.assert_array_equal(a.pre, b.pre)
        np.testing.assert_array_equal(a.calibration_y, b.calibration_y)
        np.testing.assert_allclose(b.outcome - a.outcome, 0.12 * a.assigned, atol=1e-12)

    def test_large_independent_experiment_recovers_truth(self):
        data, truth = generate(77, "positive", 100000)
        theta = cuped_theta(data.calibration_x, data.calibration_y)
        y = adjust(data.outcome, data.pre, theta, data.calibration_x.mean())
        result = difference(y[data.assigned], y[~data.assigned])
        self.assertLess(abs(result.effect - truth), 0.025)


if __name__ == "__main__":
    unittest.main()
