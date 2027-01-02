"""`_dev_dependency_ancestor`: a refused comparison is "not an ancestor", a blip is not.

A legacy `main` with history unrelated to the merge makes GitHub 404 the
`/compare/<a>...<b>` read, and the walk died on the first one instead of treating
it as the predicate's own answer (#6856). A transport failure must still propagate:
every caller walks several branches and would otherwise read a broker blip as a
verdict (#5476).
"""
import sys
import unittest
from pathlib import Path
from unittest import mock

# The card invokes unittest by file path from repository root.
sys.path.insert(0, str(Path(__file__).resolve().parent))

import otto_dev as dev

ANCESTOR = "a" * 40
DESCENDANT = "b" * 40
COMPARE = f"/repos/banodoco/Steerable-Motion/compare/{ANCESTOR}...{DESCENDANT}?per_page=1"


def comparison(status="ahead"):
    return {
        "status": status,
        "base_commit": {"sha": ANCESTOR},
        "merge_base_commit": {"sha": ANCESTOR},
    }


class DependencyAncestorTests(unittest.TestCase):
    def _walk(self, side_effect):
        with mock.patch.object(dev, "_dev_api", side_effect=side_effect) as api:
            return dev._dev_dependency_ancestor("banodoco/Steerable-Motion", ANCESTOR, DESCENDANT), api

    def test_an_ahead_or_identical_comparison_is_an_ancestor(self):
        for status in ("ahead", "identical"):
            with self.subTest(status=status):
                result, api = self._walk(lambda method, endpoint: comparison(status))
                self.assertTrue(result)
                self.assertEqual(api.call_args.args, ("GET", COMPARE))

    def test_a_diverged_comparison_is_not_an_ancestor(self):
        result, _ = self._walk(lambda method, endpoint: comparison("diverged"))
        self.assertFalse(result)

    def test_a_refused_comparison_reads_as_not_an_ancestor(self):
        def api(method, endpoint):
            raise ValueError(f"gh api GET {endpoint} failed without credentials http=404")

        result, _ = self._walk(api)
        self.assertFalse(result)

    def test_a_transport_failure_propagates_instead_of_reading_as_not_an_ancestor(self):
        def api(method, endpoint):
            raise ValueError(f"gh api GET {endpoint} failed http=503 attempt=2 elapsed=1.00s")

        with self.assertRaises(ValueError) as caught:
            self._walk(api)
        self.assertIn("http=503", str(caught.exception))

    def test_inexact_shas_still_refuse_before_any_read(self):
        with mock.patch.object(dev, "_dev_api") as api:
            with self.assertRaisesRegex(ValueError, "exact commit SHAs"):
                dev._dev_dependency_ancestor("banodoco/Steerable-Motion", "abc", DESCENDANT)
        api.assert_not_called()


if __name__ == "__main__":
    unittest.main()
