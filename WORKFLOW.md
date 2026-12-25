# Media Programmer Workflow

How technical media tasks are written, built, and checked here. The
sections follow the Media Programmer criteria in order. Everything below
uses tools in this repo, covered by 9 tests:
`python3 -m unittest discover -s tests -v`.

Production evidence is in [PORTFOLIO.md](PORTFOLIO.md) and on the
[playable portfolio page](https://saltudio.github.io/media-programmer-portfolio/).

## 1. Create technical tasks based on realistic audio, video, graphics, 3D or animation workflows

A task should come from a failure mode that happens in production.
Examples from these pipelines:

- A renderer writes frame files with chunk-dependent zero padding
  (`frame_00.png`, `frame_512.png`, `frame_0982.png`), so a plain
  `frame_%d.png` ffmpeg pattern drops frames without an error.
- An export lands at the wrong fps or resolution and nobody notices until
  delivery.
- Voiceover audio is far under the loudness target, or drifts out of sync
  with the picture.
- A long GPU render dies mid-session and segments that were not
  downloaded yet are lost.

Each task is written as a spec with five parts:

```text
Task: <one-line goal>
Input: <exact files, formats, and known defects>
Output: <exact deliverable and format>
Constraints: <tools allowed, runtime, no manual steps>
Acceptance: <machine-checkable criteria>
```

Acceptance criteria are written before the task is assigned. If a
criterion cannot be checked by a script or measured from the output, it
does not go in the spec.

## 2. Develop scripts, tools, pipelines, reference solutions and automated checks

Reference solutions are small and runnable anywhere. The toolkit is Python
standard library plus ffmpeg and ffprobe, JSON in and JSON out.

| Tool | Role |
| --- | --- |
| `src/media_toolkit.py probe` | Duration, resolution, fps, codecs, sample rate as JSON |
| `src/media_toolkit.py frames` | Frames at an interval plus a contact sheet |
| `src/media_toolkit.py scenes` | Scene-cut timestamps from ffmpeg scene scoring |
| `src/media_toolkit.py audio-check` | Integrated loudness (LUFS), true peak, loudness range, silence spans |
| `src/media_toolkit.py normalize` | Normalize to a target LUFS, then report the measured result |
| `src/media_toolkit.py validate` | Check a file against a JSON spec, exit code 0 or 1 |
| `src/media_toolkit.py sync` | Audio offset estimate from RMS envelope cross-correlation |
| `src/frame_pipeline.py` | Frame sequence to MP4, missing-index report, normalized audio mux, output validation |
| `src/blender_scene.py` | Headless Blender scene from JSON parameters, dry-run scene plan as JSON |

Pipeline patterns used in the portfolio productions:

- Procedural Blender scenes written in Python. A scene can be rebuilt
  with new parameters instead of edited by hand.
- Chunked cloud GPU rendering, T4 and L4 class. Segments are downloaded
  as they finish, so a dead session loses at most one segment. Dirty
  Latte was 1542 frames rendered this way.
- Caption timing from voiceover data, capped at two lines.
- Spec checks, contact sheets, and loudness measurement before delivery.

Automated checks return JSON. Checks that gate delivery also return an
exit code, so they can run in CI or in a batch pipeline.

- Spec validation: `validate` compares width, height, fps with tolerance,
  codecs, duration range, and audio presence against a JSON spec. Exit 0
  is pass, exit 1 is fail, and the JSON names the failing fields. Example
  spec: `examples/spec_1080x1920_30fps.json`.
- Loudness: `audio-check` measures integrated LUFS, true peak, and
  loudness range, and lists silence spans. `normalize` adjusts to a target
  and measures again, so the reported number is the result.
- Sync: `sync` cross-correlates RMS envelopes. Tests recover a known
  700 ms delay. The demo recovers a 500 ms delay as 0.5 s. This is an
  envelope method, accurate for coarse drift, not sample-accurate
  alignment.
- Scene cuts: `scenes` reports cut timestamps. The threshold is a
  trade-off. Too low invents cuts on fast motion. Too high misses soft
  transitions.
- Frame integrity: `frame_pipeline.py` reports missing frame indices
  before muxing, so a gap is caught before it becomes a shorter video.
- Reproducibility: tests generate their own sample media with ffmpeg
  lavfi sources. No fixture files, no network.

## 3. Evaluate generated code, processed media and technical deliverables

Generated work is scored against the criteria in the task spec. One
criterion checks one thing, so a failure points at one fix.

For generated code: run it, measure the output, compare against the spec.
Code that only looks right does not pass. For processed media: probe the
file, validate it against the spec, measure loudness and sync, and look
at a contact sheet. Section 7 shows one full example with pass and fail
rules.

## 4. Identify problems involving media formats, quality, synchronization, performance, rendering, reproducibility or pipeline integration

| Area | Check | Tool |
| --- | --- | --- |
| Format | Resolution, fps, codec, duration match the spec | `validate`, `probe` |
| Quality | Loudness in target range, true peak under ceiling, no unintended silence | `audio-check` |
| Synchronization | Audio offset against reference within tolerance | `sync` |
| Performance | Frame count complete, output duration matches frame count and fps | `frame_pipeline.py`, `probe` |
| Rendering | Contact sheet shows the intended scenes, cuts at expected timestamps | `frames`, `scenes` |
| Reproducibility | Same input and parameters give the same output spec, tests pass | `validate`, test suite |
| Pipeline integration | JSON output and exit codes, no prose parsing between stages | all commands |

## 5. Public proof of skill

- GitHub repository with media tools and automation scripts: this repo.
- Public demo, portfolio, and documentation: the
  [playable portfolio](https://saltudio.github.io/media-programmer-portfolio/),
  [PORTFOLIO.md](PORTFOLIO.md), and this file.
- Video, graphics, rendering, and 3D projects: eight selected productions
  with final videos in the
  [portfolio-videos-v1 release](https://github.com/saltudio/media-programmer-portfolio/releases/tag/portfolio-videos-v1),
  plus the Bentang Jawa Blender scene.
- Blender tool: `src/blender_scene.py`.
- FFmpeg project: `src/media_toolkit.py` and `src/frame_pipeline.py`.
- Open-source contribution: [lyric-motion-template](https://github.com/saltudio/lyric-motion-template),
  MIT, timed lyric lines, easing kit, camera relay. No lyrics, no audio,
  no third-party code.
- Not claimed: tools or plugins for Maya, Houdini, Unreal Engine, Unity,
  Adobe products, or DaVinci Resolve. OpenCV, digital signal processing,
  or shader projects.

## 6. Preferred qualifications

- Substantive media tool and automated workflow: the toolkit in section 2,
  built for real delivery checks.
- Python: all tools and scene builders are Python.
- Testing media outputs with reproducible checks: 9 tests with generated
  media and known answers, plus `demo/run_demo.py`.

## 7. One complete task, end to end

**Prompt.** A chunked render produced PNG frames with mixed zero padding
and a separate voiceover WAV. Deliver one vertical MP4, 1080x1920,
30 fps, H.264 with AAC audio at -14 LUFS, no dropped frames. The build
must be scriptable and report any defect.

**Input.** `render_frames/` with files like `frame_00.png`,
`frame_512.png`, `frame_0982.png`. `vo.wav` voiceover.
`examples/spec_1080x1920_30fps.json` as the delivery spec.

**Reference solution.**

```bash
python3 src/frame_pipeline.py render_frames output.mp4 --fps 30 --audio vo.wav --lufs -14
python3 src/media_toolkit.py validate output.mp4 examples/spec_1080x1920_30fps.json
python3 src/media_toolkit.py audio-check output.mp4
python3 src/media_toolkit.py sync reference.mp4 output.mp4
```

**Automated check.**

- `validate` exit code is 0.
- `audio-check` integrated loudness within 1 LU of -14 LUFS, true peak at
  or under -1 dBTP.
- Missing frame index report is empty.
- `sync` offset against the reference within 100 ms.
- Output duration matches frame count divided by fps within one frame.

**Pass and fail.** All five checks green is a pass. Any failure is a fail,
and the JSON output names the failing field. The fix is then specific:
re-render the missing frames, re-normalize, or re-mux.

## Honest limits

- `src/blender_scene.py` is verified by syntax check and dry-run scene
  plan on a machine without Blender. It has not yet produced a final
  Eevee render from this exact script. Portfolio productions used
  project-specific Blender Python scripts on cloud GPUs, not published
  here.
- Scene detection uses luma-based scoring. Reliable for hard cuts, weaker
  on dissolves and very fast motion.
- Sync estimation is envelope cross-correlation, for coarse drift.
- Characters in the portfolio productions are procedural and stylized,
  not photoreal scanned humans.
