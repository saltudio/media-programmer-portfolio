#!/usr/bin/env python3
"""Media QA and automation toolkit built on ffmpeg/ffprobe (stdlib only).

Subcommands: probe, frames, scenes, audio-check, normalize, validate, sync.
Every subcommand prints JSON so results can drive automated checks in CI.
"""
import argparse, json, math, os, re, struct, subprocess, sys, tempfile, wave

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(cmd)}\n{p.stderr[-2000:]}")
    return p

def probe(path):
    out = run(["ffprobe", "-v", "quiet", "-print_format", "json",
               "-show_format", "-show_streams", path]).stdout
    data = json.loads(out)
    video = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    audio = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    fps = None
    if video and video.get("avg_frame_rate", "0/0") != "0/0":
        num, den = video["avg_frame_rate"].split("/")
        fps = round(int(num) / int(den), 3) if int(den) else None
    return {
        "path": path,
        "duration_s": round(float(data["format"]["duration"]), 3),
        "size_bytes": int(data["format"]["size"]),
        "video": None if not video else {
            "codec": video["codec_name"], "width": video["width"],
            "height": video["height"], "fps": fps,
            "pix_fmt": video.get("pix_fmt")},
        "audio": None if not audio else {
            "codec": audio["codec_name"],
            "sample_rate": int(audio["sample_rate"]),
            "channels": audio["channels"]},
    }

def frames(path, outdir, every_s=1.0, cols=4):
    os.makedirs(outdir, exist_ok=True)
    pattern = os.path.join(outdir, "frame_%04d.png")
    run(["ffmpeg", "-y", "-v", "error", "-i", path,
         "-vf", f"fps=1/{every_s}", pattern])
    files = sorted(f for f in os.listdir(outdir) if f.startswith("frame_"))
    sheet = os.path.join(outdir, "contact_sheet.png")
    if files:
        rows = math.ceil(len(files) / cols)
        run(["ffmpeg", "-y", "-v", "error", "-i", pattern,
             "-vf", f"scale=320:-1,tile={cols}x{rows}:margin=4:padding=4",
             "-frames:v", "1", sheet])
    return {"frames": files, "count": len(files),
            "contact_sheet": sheet if files else None}

def scenes(path, threshold=0.4):
    p = subprocess.run(
        ["ffmpeg", "-i", path, "-vf",
         f"select='gt(scene,{threshold})',showinfo",
         "-fps_mode", "vfr", "-f", "null", "-"],
        capture_output=True, text=True)
    times = [round(float(t), 3)
             for t in re.findall(r"pts_time:([0-9.]+)", p.stderr)]
    return {"threshold": threshold, "cuts_s": times, "count": len(times)}

def loudness(path):
    p = subprocess.run(
        ["ffmpeg", "-i", path, "-vn", "-af",
         "loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True, text=True)
    m = re.search(r"\{\s*\"input_i\".*?\}", p.stderr, re.S)
    if not m:
        raise RuntimeError("loudnorm produced no measurements (no audio?)")
    d = json.loads(m.group(0))
    return {"integrated_lufs": float(d["input_i"]),
            "true_peak_dbtp": float(d["input_tp"]),
            "loudness_range_lu": float(d["input_lra"])}

def silences(path, noise_db=-40, min_s=0.5):
    p = subprocess.run(
        ["ffmpeg", "-i", path, "-vn", "-af",
         f"silencedetect=noise={noise_db}dB:d={min_s}", "-f", "null", "-"],
        capture_output=True, text=True)
    starts = [float(t) for t in re.findall(r"silence_start: ([0-9.]+)", p.stderr)]
    ends = [float(t) for t in re.findall(r"silence_end: ([0-9.]+)", p.stderr)]
    spans = [{"start_s": s, "end_s": e, "duration_s": round(e - s, 3)}
             for s, e in zip(starts, ends)]
    return {"noise_db": noise_db, "min_s": min_s, "silences": spans}

def normalize(src, dst, target_lufs=-14.0, true_peak=-1.0):
    run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vn", "-af",
         f"loudnorm=I={target_lufs}:TP={true_peak}:LRA=11",
         "-ar", "48000", dst])
    return {"input": src, "output": dst, "target_lufs": target_lufs,
            "measured": loudness(dst)}

def validate(path, spec):
    info = probe(path)
    checks = []
    def check(name, actual, ok):
        checks.append({"check": name, "actual": actual, "pass": bool(ok)})
    v, a = info["video"], info["audio"]
    if "width" in spec: check("width", v and v["width"], v and v["width"] == spec["width"])
    if "height" in spec: check("height", v and v["height"], v and v["height"] == spec["height"])
    if "fps" in spec:
        tol = spec.get("fps_tolerance", 0.1)
        check("fps", v and v["fps"], v and abs(v["fps"] - spec["fps"]) <= tol)
    if "video_codec" in spec:
        check("video_codec", v and v["codec"], v and v["codec"] == spec["video_codec"])
    if "audio_codec" in spec:
        check("audio_codec", a and a["codec"], a and a["codec"] == spec["audio_codec"])
    if "min_duration_s" in spec:
        check("min_duration_s", info["duration_s"], info["duration_s"] >= spec["min_duration_s"])
    if "max_duration_s" in spec:
        check("max_duration_s", info["duration_s"], info["duration_s"] <= spec["max_duration_s"])
    if "require_audio" in spec:
        check("require_audio", a is not None, (a is not None) == spec["require_audio"])
    return {"path": path, "pass": all(c["pass"] for c in checks), "checks": checks}

def _envelope(path, rate=8000, hop_ms=10):
    """RMS envelope of mono audio, one value per hop. Stdlib only."""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        tmp = f.name
    try:
        run(["ffmpeg", "-y", "-v", "error", "-i", path, "-vn",
             "-ac", "1", "-ar", str(rate), "-sample_fmt", "s16", tmp])
        with wave.open(tmp) as w:
            raw = w.readframes(w.getnframes())
    finally:
        os.unlink(tmp)
    samples = struct.unpack(f"<{len(raw)//2}h", raw)
    hop = rate * hop_ms // 1000
    env = []
    for i in range(0, len(samples) - hop, hop):
        chunk = samples[i:i + hop]
        env.append(math.sqrt(sum(s * s for s in chunk) / hop))
    mean = sum(env) / len(env) if env else 0
    return [e - mean for e in env], hop_ms

def sync_offset(reference, target, max_lag_s=5.0):
    """Estimate how much later `target` starts than `reference`, in seconds.

    Cross-correlates RMS envelopes. Positive result: target is delayed.
    """
    ref, hop_ms = _envelope(reference)
    tgt, _ = _envelope(target)
    max_lag = int(max_lag_s * 1000 / hop_ms)
    best_lag, best_score = 0, None
    for lag in range(-max_lag, max_lag + 1):
        score, n = 0.0, 0
        for i, rv in enumerate(ref):
            j = i + lag
            if 0 <= j < len(tgt):
                score += rv * tgt[j]
                n += 1
        if n and (best_score is None or score > best_score):
            best_lag, best_score = lag, score
    return {"reference": reference, "target": target,
            "offset_s": round(best_lag * hop_ms / 1000, 3),
            "meaning": "positive = target audio starts later than reference"}

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("probe"); p.add_argument("path")
    p = sub.add_parser("frames"); p.add_argument("path"); p.add_argument("outdir")
    p.add_argument("--every", type=float, default=1.0)
    p = sub.add_parser("scenes"); p.add_argument("path")
    p.add_argument("--threshold", type=float, default=0.4)
    p = sub.add_parser("audio-check"); p.add_argument("path")
    p = sub.add_parser("normalize"); p.add_argument("src"); p.add_argument("dst")
    p.add_argument("--lufs", type=float, default=-14.0)
    p = sub.add_parser("validate"); p.add_argument("path"); p.add_argument("spec")
    p = sub.add_parser("sync"); p.add_argument("reference"); p.add_argument("target")
    a = ap.parse_args(argv)
    if a.cmd == "probe": result = probe(a.path)
    elif a.cmd == "frames": result = frames(a.path, a.outdir, a.every)
    elif a.cmd == "scenes": result = scenes(a.path, a.threshold)
    elif a.cmd == "audio-check":
        result = {"loudness": loudness(a.path), **silences(a.path)}
    elif a.cmd == "normalize": result = normalize(a.src, a.dst, a.lufs)
    elif a.cmd == "sync": result = sync_offset(a.reference, a.target)
    elif a.cmd == "validate":
        with open(a.spec) as f:
            result = validate(a.path, json.load(f))
        print(json.dumps(result, indent=2))
        return 0 if result["pass"] else 1
    print(json.dumps(result, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
