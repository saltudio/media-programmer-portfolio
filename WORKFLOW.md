# Media Programmer Workflow

How I create technical media tasks, build reference solutions, and check
generated work with objective, reproducible criteria. This maps directly to
the work of a Media Programmer: realistic audio, video, graphics and 3D
tasks, scripts and pipelines, automated checks, and evaluation of generated
code and media.

Everything below is built on tools that exist in this repo and are covered
by tests (`python3 -m unittest discover -s tests -v`, 9 tests). Production
evidence is in [PORTFOLIO.md](PORTFOLIO.md): curated code-driven 3D and video
productions with final videos attached to the
[portfolio-videos-v1 release](https://github.com/saltudio/media-programmer-portfolio/releases/tag/portfolio-videos-v1).

## 1. Create technical tasks from real workflows

A good task comes from a failure mode that actually happens in production,
not from a textbook. Examples from my own pipelines:

- A renderer writes frame files with chunk-dependent zero padding
  (`frame_00.png`, `frame_512.png`, `frame_0982.png`), so a plain
  `frame_%d.png` ffmpeg pattern silently drops frames.
- An export lands at the wrong fps or resolution and nobody notices until
  delivery.
- Voiceover audio is far under the loudness target, or drifts out of sync
  with the picture.
- A long GPU render dies mid-session and un-downloaded segments are lost.

Each task is written as a spec with five parts:

```text
Task: <one-line goal>
Input: <exact files, formats, and known defects>
Output: <exact deliverable and format>
Constraints: <tools allowed, runtime, no manual steps>
Acceptance: <machine-checkable criteria, see section 3>
```

The acceptance part is written before the task is assigned. If a criterion
cannot be checked by a script or measured from the output, it does not go
in the spec.

## 2. Develop scripts, tools, pipelines, reference solutions

Reference solutions are small, dependency-light, and runnable anywhere.
The toolkit in this repo is Python standard library plus ffmpeg/ffprobe,
JSON in and JSON out:

| Tool | Role in a task pipeline |
| --- | --- |
| `src/media_toolkit.py probe` | Read duration, resolution, fps, codecs, sample rate as JSON |
| `src/media_toolkit.py frames` | Extract frames plus a contact sheet for visual review |
| `src/media_toolkit.py scenes` | Scene-cut timestamps via ffmpeg scene scoring |
| `src/media_toolkit.py audio-check` | Integrated loudness (LUFS), true peak, loudness range, silence spans |
| `src/media_toolkit.py normalize` | Normalize to a target LUFS and report the measured result |
| `src/media_toolkit.py validate` | Check a file against a JSON spec, exit code 0 or 1 |
| `src/media_toolkit.py sync` | Estimate audio sync offset by cross-correlating RMS envelopes |
| `src/frame_pipeline.py` | Frame sequence to MP4: stages mixed-padding frames under uniform names, reports missing indices, muxes loudness-normalized audio, validates output |
| `src/blender_scene.py` | Headless Blender scene from a JSON parameter file: objects, materials, spin keyframes, orbiting camera, Eevee. Plain-Python dry-run prints the validated scene plan as JSON |

Pipeline patterns proven in production (see PORTFOLIO.md):

- Procedural Blender scenes written in Python, so a scene can be rebuilt,
  re-parameterized and re-rendered reproducibly instead of hand-edited.
- Chunked cloud GPU rendering (T4 and L4 class) with segments pulled down
  as they finish, so a dead session loses at most one segment. Dirty Latte
  was 1542 frames rendered this way.
- Caption automation from voiceover timing data, capped at two lines.
- Objective QA before delivery: ffprobe spec checks, contact sheets,
  loudness measurement, frame checks.

## 3. Automated checks

Every check returns JSON and, where it gates delivery, a process exit code,
so it drops into CI or a batch render pipeline.

- **Spec validation.** `validate` compares a file against a JSON spec
  (width, height, fps with tolerance, video and audio codec, duration
  range, audio required). Exit 0 means pass, exit 1 means fail, with the
  failing fields named in the JSON output.
  Example spec: `examples/spec_1080x1920_30fps.json`.
- **Loudness.** `audio-check` measures integrated LUFS, true peak and
  loudness range, and lists silence spans. `normalize` adjusts to a target
  LUFS and re-measures, so the reported number is the result, not the
  request.
- **Sync.** `sync` cross-correlates RMS envelopes of two files and reports
  the offset. In tests it recovers a known 700 ms delay, and the demo
  recovers an exact 500 ms delay as 0.5 s. It is an envelope method, so it
  is accurate for coarse drift, not sample-accurate alignment.
- **Scene cuts.** `scenes` reports cut timestamps from ffmpeg scene
  scoring. The threshold is a trade-off: too low invents cuts on fast
  motion, too high misses soft transitions. Tests verify cuts at known
  timestamps in generated media.
- **Frame integrity.** `frame_pipeline.py` reports missing frame indices
  before muxing, so a gap fails loudly instead of producing a shortened
  video.
- **Reproducibility.** Tests generate their own sample media with ffmpeg
  lavfi sources, so the checks run anywhere with no fixture files and no
  network.

## 4. Evaluate generated code and media

Generated work is scored against the same criteria the task spec promised.
One criterion checks exactly one thing, so a failure points at one fix.

| Area | Objective check | Tool |
| --- | --- | --- |
| Format | Resolution, fps, codec, duration match the spec | `validate`, `probe` |
| Quality | Loudness within target range, true peak under ceiling, no unintended silence spans | `audio-check` |
| Synchronization | Audio offset against reference within tolerance | `sync` |
| Performance | Render or processing completes inside the stated budget, output frame count complete | `frame_pipeline.py` missing-index report, `probe` duration |
| Rendering | Contact sheet shows the intended scenes, scene cuts at expected timestamps | `frames`, `scenes` |
| Reproducibility | Same input and parameters produce the same output spec on a clean run, tests pass | `validate`, test suite |
| Pipeline integration | Exit codes and JSON output let the next stage consume the result without parsing prose | all commands |

For generated code, the same rule applies: run it, measure the output,
compare against the spec. Code that only looks right does not pass.

## 5. One complete task, end to end

**Prompt.** A chunked render produced a folder of PNG frames with mixed
zero padding and a separate voiceover WAV. Deliver one vertical MP4,
1080x1920, 30 fps, H.264 with AAC audio at -14 LUFS, with no dropped
frames. The build must be scriptable and fail loudly on any defect.

**Input.**

- `render_frames/` with files like `frame_00.png`, `frame_512.png`,
  `frame_0982.png`
- `vo.wav` voiceover
- `examples/spec_1080x1920_30fps.json` as the delivery spec

**Reference solution.**

```bash
python3 src/frame_pipeline.py render_frames output.mp4 --fps 30 --audio vo.wav --lufs -14
python3 src/media_toolkit.py validate output.mp4 examples/spec_1080x1920_30fps.json
python3 src/media_toolkit.py audio-check output.mp4
python3 src/media_toolkit.py sync reference.mp4 output.mp4
```

The pipeline stages frames under uniform names, reports any missing index,
muxes at a fixed fps, loudness-normalizes the audio, and validates the
result before returning.

**Automated check.**

- `validate` exit code is 0.
- `audio-check` integrated loudness is within 1 LU of -14 LUFS and true
  peak is at or under -1 dBTP.
- Missing frame index report is empty.
- `sync` offset against the reference is within 100 ms.
- Output duration matches frame count divided by fps within one frame.

**Pass / fail.** All five checks green is a pass. Any single failure is a
fail, and the JSON output names the failing field, so the fix is specific:
re-render the missing frames, re-normalize, or re-mux. No partial credit
for a video that merely plays.

## Honest limits

- `src/blender_scene.py` is verified by syntax check and dry-run scene plan
  on a machine without Blender. It has not yet produced a final Eevee
  render from this exact script. The productions in PORTFOLIO.md were made
  with project-specific Blender Python scripts on cloud GPUs, which are not
  published here.
- Scene detection uses luma-based scene scoring. It is reliable for hard
  cuts, weaker on dissolves and very fast motion.
- Sync estimation is envelope cross-correlation: good for coarse drift,
  not a substitute for sample-accurate alignment.
- Characters in the portfolio productions are procedural and stylized, not
  photoreal scanned humans.
