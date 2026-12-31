"""Tests of check_parts.py, of the skill check-prop-geometry."""

import contextlib
import copy
import io
import json
import pathlib
import sys
import tempfile
import unittest

SCRIPTS = (
    pathlib.Path(__file__).resolve().parent.parent / ".claude/skills/check-prop-geometry/scripts"
)
sys.path.insert(0, str(SCRIPTS))
import check_parts  # noqa: E402

HERE = SCRIPTS
GOOD = json.loads((HERE / "parts_example.json").read_text(encoding="utf-8"))


def codes(data):
    return {line.split()[0] for line in check_parts.check(data)}


def changed(index, **fields):
    data = copy.deepcopy(GOOD)
    data["parts"][index].update(fields)
    return data


def hinge(**fields):
    return changed(1, hinge={**GOOD["parts"][1]["hinge"], **fields})


def run(content):
    with tempfile.TemporaryDirectory() as folder:
        path = pathlib.Path(folder) / "parts.json"
        path.write_text(content, encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return check_parts.main([str(path)])


class Good(unittest.TestCase):
    def test_example_has_no_fault(self):
        self.assertEqual(check_parts.check(GOOD), [])

    def test_exit_code_0(self):
        self.assertEqual(run(json.dumps(GOOD)), 0)

    def test_gap_with_a_reason(self):
        self.assertEqual(
            codes(
                changed(
                    3,
                    at=[0, 0, 300],
                    no_touch="held by a chain",
                    hinge={**GOOD["parts"][3]["hinge"], "off_body": "chain"},
                )
            ),
            set(),
        )

    def test_slide(self):
        data = changed(2, slide={"axis": [0, -1, 0], "limits": [0, 30], "from": "inferred"})
        del data["parts"][2]["hinge"]
        self.assertEqual(codes(data), set())


class Bad(unittest.TestCase):
    def test_one_millimetre_in_a_list_in_metres(self):
        data = copy.deepcopy(GOOD)
        data["unit"] = "m"
        for part in data["parts"]:
            part["size"] = [v / 1000 for v in part["size"]]
            part["at"] = [v / 1000 for v in part["at"]]
        data["parts"][1]["at"][2] += 0.95
        self.assertIn("TOUCH", codes(data))

    def test_unknown_unit(self):
        self.assertIn("UNIT", codes({**copy.deepcopy(GOOD), "unit": "inch"}))

    def test_huge_number_is_a_fault_and_not_a_crash(self):
        self.assertIn("AT", codes(changed(1, at=[1e200, 0, 0])))

    def test_duplicate_name(self):
        self.assertIn("DUPLICATE", codes(changed(2, name="lid")))

    def test_name_with_tool_suffix(self):
        self.assertIn("NAME", codes(changed(2, name="latch.001")))

    def test_a_name_as_in_the_naming_rules_is_fine(self):
        self.assertNotIn("NAME", codes(changed(2, name="SM_Latch_01")))

    def test_a_bad_name_does_not_say_that_there_is_no_root(self):
        self.assertEqual({"NAME", "PARENT"}, set(codes(changed(0, name="body.001"))))

    def test_missing_parent(self):
        self.assertIn("PARENT", codes(changed(1, parent="chassis")))

    def test_parent_of_wrong_type(self):
        self.assertIn("PARENT", codes(changed(1, parent=["body"])))

    def test_cycle_reported_once(self):
        faults = check_parts.check(changed(1, parent="handle"))
        self.assertEqual(sum(line.startswith("CYCLE") for line in faults), 1)

    def test_own_parent(self):
        self.assertIn("CYCLE", codes(changed(1, parent="lid")))

    def test_two_roots(self):
        self.assertIn("ROOT", codes(changed(1, parent=None)))

    def test_sizes(self):
        for size in (
            [400, 0, 40],
            [400, -1, 40],
            [400, 200],
            [400, "200", 40],
            [400, float("nan"), 40],
            [True, 200, 40],
            None,
        ):
            with self.subTest(size=size):
                self.assertIn("SIZE", codes(changed(1, size=size)))

    def test_axis_length(self):
        for axis in ([2, 0, 0], [0, 0, 0], [1, 1, 0], None):
            with self.subTest(axis=axis):
                self.assertIn("AXIS", codes(hinge(axis=axis)))

    def test_limits(self):
        for limits in ([0, -110], [0, 0], [10, 90], [-110], None):
            with self.subTest(limits=limits):
                self.assertIn("LIMITS", codes(hinge(limits_deg=limits)))

    def test_floating_part(self):
        self.assertIn("TOUCH", codes(changed(3, at=[0, 0, 250])))

    def test_empty_reason(self):
        self.assertIn("TOUCH", codes(changed(3, no_touch=" ")))

    def test_hinge_in_the_air(self):
        self.assertIn("HINGE", codes(hinge(point=[0, 100, 300])))

    def test_misspelt_field(self):
        self.assertIn(
            "FIELD", codes(changed(1, hinge={**GOOD["parts"][1]["hinge"], "limit": [0, 1]}))
        )

    def test_critical_unknown(self):
        self.assertIn("UNKNOWN", codes(changed(1, **{"from": ["observed", "unknown", "observed"]})))

    def test_from_of_wrong_type(self):
        self.assertIn("FROM", codes(changed(1, **{"from": [["observed"], "inferred", "observed"]})))

    def test_unseen_empty(self):
        self.assertIn("UNSEEN", codes(changed(1, unseen="")))

    def test_root_moves(self):
        self.assertIn("MOTION", codes(changed(0, hinge=GOOD["parts"][1]["hinge"])))

    def test_unit_scales_the_gap(self):
        def lifted(unit, factor, up):
            data = copy.deepcopy(GOOD)
            data["unit"] = unit
            for part in data["parts"]:
                part.pop("hinge", None)
                part["size"] = [v * factor for v in part["size"]]
                part["at"] = [v * factor for v in part["at"]]
            data["parts"][1]["at"][2] += up * factor
            return codes(data)

        for unit, factor in (("mm", 1), ("cm", 0.1), ("m", 0.001)):
            self.assertNotIn("TOUCH", lifted(unit, factor, 0.5), unit)
            self.assertIn("TOUCH", lifted(unit, factor, 40), unit)
        self.assertIn("UNIT", codes({**GOOD, "unit": "ells"}))

    def test_exit_codes(self):
        self.assertEqual(run(json.dumps(changed(1, parent="x"))), 1)
        self.assertEqual(run("{"), 2)
        self.assertEqual(run('{"object": "a", "object": "b"}'), 2)
        self.assertEqual(run("[]"), 1)
