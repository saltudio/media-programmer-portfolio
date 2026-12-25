#!/usr/bin/env python3
"""End-to-end demo: generate sample media, run every tool, save results.

Outputs land next to this script: sample.mp4, frames/ (with contact sheet),
from_frames.mp4, results.json.
"""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import media_toolkit as mt
from frame_pipeline import frames_to_mp4
import blender_scene

def ffmpeg(args):
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, check=True)

def main():
    sample = os.path.join(HERE, "sample.mp4")
    # Moving test pattern with timecode + tone bursts and a silent gap.
    ffmpeg(["-f", "lavfi", "-i", "testsrc2=s=640x360:r=30:d=6",
            "-f", "lavfi", "-i",
            "aevalsrc='sin(2*PI*440*t)*gt(sin(2*PI*0.25*t),0)':d=6:s=44100",
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
            "-shortest", sample])
    delayed = os.path.join(HERE, "sample_delayed.wav")
    ffmpeg(["-i", sample, "-vn", "-af", "adelay=500:all=1", delayed])

    frames_dir = os.path.join(HERE, "frames")
    results = {
        "probe": mt.probe(sample),
        "frames": mt.frames(sample, frames_dir, every_s=1.0),
        "scenes": mt.scenes(sample, threshold=0.4),
        "audio_check": {"loudness": mt.loudness(sample),
                        **mt.silences(sample)},
        "sync": mt.sync_offset(sample, delayed),
        "validate": mt.validate(sample, {"width": 640, "height": 360,
                                         "fps": 30, "video_codec": "h264",
                                         "require_audio": True}),
        "frame_pipeline": frames_to_mp4(
            frames_dir, os.path.join(HERE, "from_frames.mp4"), fps=30),
        "blender_plan": blender_scene.plan(blender_scene.load_params(
            os.path.join(HERE, "..", "examples", "blender_params.json"))),
    }
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(results, f, indent=2)
    print(json.dumps(results, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
