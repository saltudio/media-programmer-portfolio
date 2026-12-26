# Media QA and Automation Toolkit

Python tools for media quality checks and render pipelines. Built on
ffmpeg and ffprobe, standard library only. Every command prints JSON.
Validation returns an exit code, so the tools can run in CI or in a batch
render pipeline.

The tools come from production work on vertical video: Blender and
Remotion renders, frame-sequence muxing, loudness checks, and spec
validation before delivery.

**Playable portfolio: https://saltudio.github.io/media-programmer-portfolio/**
Press play on each production there. GitHub markdown cannot play release
videos inline.

- [PORTFOLIO.md](PORTFOLIO.md): selected 3D productions, stills, final
  videos, pipeline notes, honest limits.
- [WORKFLOW.md](WORKFLOW.md): how technical tasks are written, checked,
  and evaluated with this toolkit.

## Criteria, in order

### 1. Create technical tasks based on realistic audio, video, graphics, 3D or animation workflows

[WORKFLOW.md](WORKFLOW.md) section 1. Tasks are written from failure modes
seen in production, for example mixed frame padding that makes ffmpeg drop
frames. Each task spec states input, output, constraints, and acceptance
criteria that a script can check.

### 2. Develop scripts, plugins, tools, pipelines, reference solutions and automated checks

- `src/media_toolkit.py`: seven subcommands, `probe`, `frames`, `scenes`,
  `audio-check`, `normalize`, `validate`, `sync`.
- `src/frame_pipeline.py`: frame sequence to MP4. It stages mixed-padding
  frames under uniform names, reports missing frame indices, muxes
  loudness-normalized audio, and validates the output.
- `src/blender_scene.py`: headless Blender scene from a JSON parameter
  file. Objects, materials, spin keyframes, orbiting camera, sun light,
  Eevee. A plain Python dry-run prints the validated scene plan as JSON.
- Automated checks: `validate` exit code 0 or 1, `audio-check` loudness
  and true peak, `sync` offset estimate, `scenes` cut timestamps.
- Reference solution: one complete task with commands and pass criteria in
  [WORKFLOW.md](WORKFLOW.md) section 7.

### 3. Evaluate generated code, processed media and technical deliverables

[WORKFLOW.md](WORKFLOW.md) section 3. Generated work is run and measured
against the task spec. One criterion checks one thing, so a failure points
at one fix.

### 4. Identify problems involving media formats, quality, synchronization, performance, rendering, reproducibility or pipeline integration

[WORKFLOW.md](WORKFLOW.md) section 4 has the check for each area: format
with `validate` and `probe`, quality with `audio-check`, synchronization
with `sync`, performance and rendering with frame counts, contact sheets,
and scene cuts, reproducibility with the test suite, pipeline integration
with JSON output and exit codes.

### 5. Public proof of skill

- GitHub repository with media tools and automation scripts: this repo,
  `src/`, `tests/`, `demo/`, `examples/`.
- Public demo, portfolio, and documentation: the
  [playable portfolio](https://saltudio.github.io/media-programmer-portfolio/),
  [PORTFOLIO.md](PORTFOLIO.md), and [WORKFLOW.md](WORKFLOW.md).
- Video, graphics, rendering, and 3D projects: eight selected productions
  with final videos in the
  [portfolio-videos-v1 release](https://github.com/saltudio/media-programmer-portfolio/releases/tag/portfolio-videos-v1),
  plus the Simpang Lima Gumul city model (Blender, OpenStreetMap data,
  © OpenStreetMap contributors, ODbL) and the Bentang Jawa Blender scene.
- Blender tool: `src/blender_scene.py`, JSON-driven headless scene builder.
- FFmpeg project: `src/media_toolkit.py` and `src/frame_pipeline.py`.
- Open-source contribution: [lyric-motion-template](https://github.com/saltudio/lyric-motion-template),
  MIT, timed lyric lines, easing kit, camera relay. No lyrics, no audio,
  no third-party code.
- Not claimed: tools or plugins for Maya, Houdini, Unreal Engine, Unity,
  Adobe products, or DaVinci Resolve. OpenCV, digital signal processing,
  or shader projects.

### 6. Preferred qualifications

- Substantive media tool and automated workflow: the toolkit above, used
  for spec validation, loudness, sync, scene cuts, and frame muxing.
- Python: all tools and scene builders are Python, standard library plus
  ffmpeg and ffprobe.
- Testing media outputs with reproducible checks: 9 tests generate their
  own sample media and verify known answers. Run
  `python3 -m unittest discover -s tests -v`.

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

## Repository structure

```text
docs/index.html   GitHub Pages playable portfolio
PORTFOLIO.md      Selected productions, stills, pipeline notes, honest limits
WORKFLOW.md       Task creation, evaluation, problem checks, example task
src/              media_toolkit.py, frame_pipeline.py, blender_scene.py
tests/            9 tests with generated sample media
demo/             run_demo.py, results.json
examples/         Spec JSON and Blender parameter JSON
assets/           Still frames from the final renders
```

## Tests and demo

```bash
python3 -m unittest discover -s tests -v
python3 demo/run_demo.py
```

The tests generate sample media with ffmpeg lavfi sources and check probe
values, frame and contact-sheet extraction, scene cuts at known
timestamps, loudness and silence detection, normalization toward target,
spec validation pass and fail, sync offset recovery on a known 700 ms
delay, mixed-padding frame muxing, and the Blender dry-run plan.

The demo generates a 6 second 640x360 clip, runs the checks, recovers a
500 ms audio delay as 0.5 s, and writes results to `demo/results.json`.

## Requirements

Python 3.10+, ffmpeg and ffprobe on PATH. Blender 4.x only for actual
renders through `blender_scene.py`. Everything else runs without it.

## Honest limits

`src/blender_scene.py` is verified by syntax check and dry-run scene plan
on a machine without Blender. It has not yet produced a final Eevee render
from this exact script. The productions in PORTFOLIO.md used
project-specific Blender Python scripts on cloud GPUs. Those scripts are
not published here.

## License

MIT. See [LICENSE](LICENSE).
