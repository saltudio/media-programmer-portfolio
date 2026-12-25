# Media QA and Automation Toolkit

Python tools for automated media quality checks and render pipelines, built
on ffmpeg/ffprobe with the standard library only. Every command prints JSON
and validation returns a process exit code, so the tools drop straight into
CI or batch render pipelines.

Built from production experience shipping vertical video: Blender and
Remotion renders, frame-sequence muxing, loudness checks, and spec
validation before delivery.

See [PORTFOLIO.md](PORTFOLIO.md) for the 3D productions behind this
toolkit: procedural Blender scenes, chunked cloud GPU rendering, frame
pipelines and caption automation, with stills and final videos from the
real renders. See [WORKFLOW.md](WORKFLOW.md) for the task creation,
automated check, and evaluation workflow built on this toolkit.

## Problem

Media pipelines fail quietly: a renderer writes frame files with inconsistent
zero padding and ffmpeg silently drops frames, an export lands at the wrong
fps or resolution, audio is 10 LUFS under target, or a voice track drifts
half a second out of sync. These tools turn each of those failure modes into
a reproducible, scriptable check with objective pass/fail output.

## Features

`src/media_toolkit.py`: one CLI, seven subcommands:

| Command | What it does |
| --- | --- |
| `probe` | Duration, resolution, fps, codecs, sample rate as JSON |
| `frames` | Extract frames at an interval plus a tiled contact sheet |
| `scenes` | Scene-cut timestamps via ffmpeg scene scoring |
| `audio-check` | Integrated loudness (LUFS), true peak, loudness range, silence spans |
| `normalize` | Loudness-normalize audio to a target LUFS and report the measured result |
| `validate` | Check a file against a JSON spec (size, fps, codecs, duration, audio); exit 0/1 |
| `sync` | Estimate audio sync offset between two files by cross-correlating RMS envelopes |

`src/frame_pipeline.py`: frame sequence to MP4. Handles the mixed
zero-padding that Remotion and chunked renders produce (`frame_00.png`,
`frame_512.png`, `frame_0982.png`) by staging uniformly named symlinks,
reports missing frame indices, muxes loudness-normalized audio, and
validates the output.

`src/blender_scene.py`: headless Blender procedural scene renderer driven
by a JSON parameter file (objects, materials, spin keyframes, orbiting
camera, sun light, Eevee). Runs inside Blender for real renders and as a
plain Python dry-run elsewhere, printing the validated scene plan as JSON
so the automation contract is testable without Blender installed.

## Usage

```bash
python3 src/media_toolkit.py probe video.mp4
python3 src/media_toolkit.py frames video.mp4 out_frames --every 2
python3 src/media_toolkit.py scenes video.mp4 --threshold 0.4
python3 src/media_toolkit.py audio-check video.mp4
python3 src/media_toolkit.py normalize voice.wav voice_norm.wav --lufs -14
python3 src/media_toolkit.py validate video.mp4 examples/spec_1080x1920_30fps.json
python3 src/media_toolkit.py sync reference.mp4 dubbed.mp4

python3 src/frame_pipeline.py render_frames output.mp4 --fps 30 --audio vo.wav
blender -b --python src/blender_scene.py -- examples/blender_params.json
python3 src/blender_scene.py --dry-run examples/blender_params.json
```

## Architecture

- Standard library only. ffmpeg/ffprobe do the media work; Python handles
  orchestration, parsing, and the sync-offset correlation.
- JSON in, JSON out. Specs and scene parameters are JSON files, results are
  JSON on stdout, validation failures are exit codes.
- No state. Each command is independent and safe to run in parallel batches.

## QA checks and tests

`tests/test_media_toolkit.py` generates its own sample media with ffmpeg
lavfi sources and verifies behavior end to end: probe values, frame and
contact-sheet extraction, scene cuts at known timestamps, loudness and
silence detection, normalization moving loudness toward target, spec
validation pass and fail, sync offset recovery on a known 700 ms delay,
mixed-padding frame muxing, and the Blender dry-run plan.

```bash
python3 -m unittest discover -s tests -v
# Ran 9 tests in ~2.3s: OK
```

## Demo

```bash
python3 demo/run_demo.py
```

Generates a 6 second 640x360 test clip, then runs probe, frame extraction
with contact sheet, scene detection, loudness and silence analysis, sync
estimation against a copy delayed by exactly 500 ms (recovered offset:
0.5 s), spec validation, the frame pipeline, and the Blender scene plan.
Results are written to `demo/results.json`, frames and contact sheet to
`demo/frames/`.

## Requirements

Python 3.10+, ffmpeg and ffprobe on PATH. Blender 4.x only for actual
renders through `blender_scene.py`; everything else runs without it.

## License

MIT. See [LICENSE](LICENSE).
