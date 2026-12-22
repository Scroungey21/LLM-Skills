"""Run with python -B tools/animation/test_motion.py from the skill root."""
import unittest
from pathlib import Path
import json
from check_motion import measure, project


class MotionTests(unittest.TestCase):
    def setUp(self):
        path = Path(__file__).with_name("example.jsonl")
        self.rows = [json.loads(line) for line in path.read_text().splitlines()]

    def test_matched_camera_and_plant(self):
        report = measure(self.rows)
        self.assertEqual(report["status"], "CHECKED")
        self.assertEqual(report["counts"]["cameraSteps"], 2)
        self.assertEqual(report["shots"][0]["maxAnchorPx"], 0)
        self.assertEqual(report["shots"][1]["maxSpeed"], 0)

    def test_slip_not_hidden_by_moving_anchor(self):
        a = self.rows[1]["actors"][0]
        a["feet"][0][0] += 4
        a["anchors"][0][0] += 4/540
        self.assertEqual(measure(self.rows)["flags"][0]["kind"], "foot_slide")

    def test_no_invented_coverage(self):
        for row in self.rows:
            row["actors"] = []
        self.assertEqual(measure(self.rows)["status"], "PARTIAL")

    def test_broken_elbow_and_reversed_hand(self):
        arm = self.rows[2]["actors"][0]["arms"][0]
        arm.update(elbow=[550, 420], wrist=[526, 526], palm=[504, 504])
        self.assertEqual({x["kind"] for x in measure(self.rows)["flags"]}, {"reversed_elbow", "wrist"})

    def test_invalid_trace(self):
        with self.assertRaises(ValueError):
            measure(self.rows[::2])
        with self.assertRaises(ValueError):
            project([0]*16, [0]*3, (1080, 1920))

    def test_sign_of_quaternion_does_not_create_rotation(self):
        self.rows[1]["q"][-1] = -1
        self.assertEqual(measure(self.rows)["shots"][0]["maxAngleStep"], 0)

    def test_lift_and_replant(self):
        self.rows[1]["actors"][0]["planted"] = [False]
        self.rows[2]["actors"][0].update(anchors=[[.5,0,0]], feet=[[702,960]])
        self.assertFalse(measure(self.rows)["flags"])


if __name__ == "__main__":
    unittest.main()
