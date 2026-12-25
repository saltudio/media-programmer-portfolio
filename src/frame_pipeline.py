#!/usr/bin/env python3
"""Frame-sequence to MP4 pipeline (Remotion/Blender render output).

Renderers such as Remotion write frame files with chunk-dependent zero
padding (frame_00.png, frame_512.png, frame_0982.png), so a plain
frame_%d.png ffmpeg pattern silently drops frames. This pipeline stages
uniformly named symlinks in a temp dir, muxes at a fixed fps, optionally
adds a loudness-normalized audio track, and validates the result.
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from media_toolkit import run, validate

def collect_frames(frames_dir):
    files = []
    for name in os.listdir(frames_dir):
        m = re.search(r"(\d+)\.(png|jpg|jpeg)$", name, re.I)
        if m:
            files.append((int(m.group(1)), os.path.join(frames_dir, name)))
    files.sort()
    if not files:
        raise RuntimeError(f"no frame images found in {frames_dir}")
    indices = [i for i, _ in files]
    gaps = [i for i in range(indices[0], indices[-1] + 1) if i not in set(indices)]
    return files, gaps

def frames_to_mp4(frames_dir, output, fps=30, audio=None, target_lufs=-14.0):
    files, gaps = collect_frames(frames_dir)
    stage = tempfile.mkdtemp(prefix="frames-stage-")
    try:
        for n, (_, src) in enumerate(files):
            ext = os.path.splitext(src)[1].lower()
            os.symlink(os.path.abspath(src),
                       os.path.join(stage, f"frame_{n:05d}{ext}"))
        ext = os.path.splitext(files[0][1])[1].lower()
        cmd = ["ffmpeg", "-y", "-v", "error", "-framerate", str(fps),
               "-i", os.path.join(stage, f"frame_%05d{ext}")]
        if audio:
            cmd += ["-i", audio]
        cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(fps)]
        if audio:
            cmd += ["-af", f"loudnorm=I={target_lufs}:TP=-1:LRA=11",
                    "-c:a", "aac", "-shortest"]
        cmd += [output]
        run(cmd)
    finally:
        shutil.rmtree(stage, ignore_errors=True)
    report = validate(output, {"fps": fps, "video_codec": "h264",
                                "require_audio": bool(audio)})
    return {"output": output, "frames_used": len(files),
            "missing_frame_indices": gaps, "validation": report}

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("frames_dir"); ap.add_argument("output")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--audio"); ap.add_argument("--lufs", type=float, default=-14.0)
    a = ap.parse_args(argv)
    result = frames_to_mp4(a.frames_dir, a.output, a.fps, a.audio, a.lufs)
    print(json.dumps(result, indent=2))
    return 0 if result["validation"]["pass"] else 1

if __name__ == "__main__":
    sys.exit(main())
