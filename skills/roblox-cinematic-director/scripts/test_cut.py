import json
from pathlib import Path
import unittest
from cut import plan, review_frames


class CutTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((Path(__file__).parents[1] / "assets/passenger.json").read_text())

    def test_boundaries(self):
        fps, rows = plan(self.data)
        self.assertEqual(rows[0][1], 0)
        self.assertEqual(rows[-1][2] / fps, 7.2)
        self.assertEqual([r[2] for r in rows[:-1]], [r[1] for r in rows[1:]])

    def test_invalid_edits(self):
        for key, value in (("frames", 0), ("frames", 1.5), ("id", "02"), ("mode", "loop")):
            with self.subTest(key=key), self.assertRaises(ValueError):
                plan(dict(self.data, shots=[dict(self.data["shots"][0], **{key: value}),
                                           self.data["shots"][1]]))

    def test_review_timing(self):
        shots = self.data["shots"][:2]
        for shot in shots:
            shot.pop("review", None)
        shots[1].update(mode="play", frame=101)
        _, rows = plan(dict(self.data, shots=shots))
        self.assertEqual(review_frames(shots, rows), [])
        shots[0]["review"] = [{"offset":35, "label":"Held"}]
        shots[1]["review"] = [{"offset":0, "label":"Start"}, {"offset":7, "label":"Turn"},
                              {"offset":14, "label":"Exit"}]
        self.assertEqual(review_frames(shots, rows), [
            ("01", 35, 1, "Held"), ("02", 36, 101, "Start"),
            ("02", 43, 108, "Turn"), ("02", 50, 115, "Exit")])

    def test_invalid_review(self):
        shots = self.data["shots"]
        _, rows = plan(self.data)
        point = {"offset":2, "label":"Turn"}
        for value in [None, [None], [{}], [dict(point, label=" ")], [point, point],
                      [point, dict(point, offset=1)],
                      *[[dict(point, offset=x)] for x in (-1, 36, True, 1.5)]]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                shots[0]["review"] = value
                review_frames(shots, rows)


if __name__ == "__main__":
    unittest.main()
