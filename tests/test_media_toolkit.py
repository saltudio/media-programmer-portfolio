import json, os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import media_toolkit as mt
from frame_pipeline import frames_to_mp4
import blender_scene

def ffmpeg(args):
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, check=True)

class MediaToolkitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.mkdtemp()
        cls.clip = os.path.join(cls.dir, "clip.mp4")
        # 3 seconds: red, green, blue segments + 440Hz tone. Hard scene cuts.
        ffmpeg(["-f", "lavfi", "-i", "color=white:s=320x240:r=30:d=1",
                "-f", "lavfi", "-i", "color=black:s=320x240:r=30:d=1",
                "-f", "lavfi", "-i", "color=white:s=320x240:r=30:d=1",
                "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
                "-filter_complex", "[0][1][2]concat=n=3:v=1:a=0[v]",
                "-map", "[v]", "-map", "3:a", "-c:v", "libx264",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", cls.clip])

    def test_probe(self):
        info = mt.probe(self.clip)
        self.assertEqual(info["video"]["width"], 320)
        self.assertEqual(info["video"]["height"], 240)
        self.assertAlmostEqual(info["video"]["fps"], 30, delta=0.1)
        self.assertAlmostEqual(info["duration_s"], 3, delta=0.2)
        self.assertEqual(info["audio"]["codec"], "aac")

    def test_frames_and_contact_sheet(self):
        out = os.path.join(self.dir, "frames")
        result = mt.frames(self.clip, out, every_s=1.0)
        self.assertGreaterEqual(result["count"], 3)
        self.assertTrue(os.path.getsize(result["contact_sheet"]) > 0)

    def test_scene_cuts(self):
        result = mt.scenes(self.clip, threshold=0.3)
        self.assertEqual(result["count"], 2)
        self.assertAlmostEqual(result["cuts_s"][0], 1.0, delta=0.15)
        self.assertAlmostEqual(result["cuts_s"][1], 2.0, delta=0.15)

    def test_loudness_and_silence(self):
        loud = mt.loudness(self.clip)
        self.assertLess(loud["integrated_lufs"], 0)
        quiet = os.path.join(self.dir, "quiet.wav")
        ffmpeg(["-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono:d=1",
                "-filter_complex", "[0][1]concat=n=2:v=0:a=1", quiet])
        spans = mt.silences(quiet)["silences"]
        self.assertEqual(len(spans), 1)
        self.assertAlmostEqual(spans[0]["start_s"], 1.0, delta=0.15)

    def test_normalize_moves_toward_target(self):
        src = os.path.join(self.dir, "soft.wav")
        dst = os.path.join(self.dir, "normalized.wav")
        ffmpeg(["-f", "lavfi", "-i", "sine=frequency=440:duration=2",
                "-af", "volume=-30dB", src])
        before = mt.loudness(src)["integrated_lufs"]
        result = mt.normalize(src, dst, target_lufs=-14.0)
        after = result["measured"]["integrated_lufs"]
        self.assertLess(abs(after - (-14.0)), abs(before - (-14.0)))

    def test_validate_pass_and_fail(self):
        spec = {"width": 320, "height": 240, "fps": 30,
                "video_codec": "h264", "require_audio": True,
                "min_duration_s": 2.5, "max_duration_s": 3.5}
        self.assertTrue(mt.validate(self.clip, spec)["pass"])
        bad = dict(spec, width=1920)
        self.assertFalse(mt.validate(self.clip, bad)["pass"])

    def test_sync_offset(self):
        ref = os.path.join(self.dir, "ref.wav")
        delayed = os.path.join(self.dir, "delayed.wav")
        # Burst pattern so the envelope has structure to correlate.
        ffmpeg(["-f", "lavfi", "-i",
                "aevalsrc='sin(2*PI*440*t)*gt(sin(2*PI*0.5*t),0)':d=4:s=44100",
                ref])
        ffmpeg(["-i", ref, "-af", "adelay=700:all=1", delayed])
        result = mt.sync_offset(ref, delayed)
        self.assertAlmostEqual(result["offset_s"], 0.7, delta=0.05)

    def test_frame_pipeline_mixed_padding(self):
        frames_dir = os.path.join(self.dir, "render_frames")
        os.makedirs(frames_dir)
        # Simulate Remotion chunk-dependent padding: frame_00, frame_1, frame_002...
        names = ["frame_00.png", "frame_1.png", "frame_002.png",
                 "frame_3.png", "frame_04.png", "frame_005.png"]
        for i, name in enumerate(names):
            ffmpeg(["-f", "lavfi", "-i",
                    f"color=c=0x{i*40:02x}4080:s=160x120", "-frames:v", "1",
                    os.path.join(frames_dir, name)])
        out = os.path.join(self.dir, "from_frames.mp4")
        result = frames_to_mp4(frames_dir, out, fps=30)
        self.assertEqual(result["frames_used"], 6)
        self.assertEqual(result["missing_frame_indices"], [])
        self.assertTrue(result["validation"]["pass"])

    def test_blender_dry_run(self):
        params = blender_scene.load_params(None)
        plan = blender_scene.plan(params)
        self.assertEqual(plan["resolution"], [1080, 1920])
        self.assertEqual(plan["duration_s"], 2.0)

if __name__ == "__main__":
    unittest.main()
