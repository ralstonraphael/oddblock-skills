from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from layback import layback, probe


class LaybackTest(unittest.TestCase):
    def test_replacement(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            movie, wav, output = [root / name for name in ("in.mp4", "mix.wav", "new.mp4")]
            ff = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i"]
            subprocess.run(ff + ["color=s=64x64:r=30:d=1", "-f", "lavfi", "-i",
                                 "anullsrc=d=1", "-c:v", "libx264", movie], check=True)
            subprocess.run(ff + ["sine=duration=0.9", wav], check=True)
            with self.assertRaisesRegex(ValueError, "one frame"):
                layback(movie, wav, output)
            self.assertFalse(output.exists())
            subprocess.run(ff + ["sine=duration=0.98", wav], check=True)
            layback(movie, wav, output)
            self.assertEqual(probe(output, "v")["nb_frames"], "30")
            self.assertEqual(float(probe(output, "a")["duration"]), 1)
            with self.assertRaises(FileExistsError):
                layback(movie, wav, output)


if __name__ == "__main__":
    unittest.main()
