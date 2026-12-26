# 3D and Media Programming Portfolio

Production work by Achmad Faizal (Saltudio), 3D artist and media
programmer. Selected 3D productions built with code: procedural Blender
scenes written in Python, chunked GPU rendering on cloud notebooks,
ffmpeg frame muxing, and caption timing from voiceover data.

## ▶ Watch the videos inline: https://saltudio.github.io/media-programmer-portfolio/

GitHub markdown cannot play release videos inline, so the playable
portfolio lives on GitHub Pages. Every production below plays there with
controls. On this page, click any still to watch or download the final
video. Videos are attached to the
[portfolio-videos-v1 release](https://github.com/saltudio/media-programmer-portfolio/releases/tag/portfolio-videos-v1),
uploaded as rendered with no re-encode. Resolution and duration were
verified by ffprobe. See [WORKFLOW.md](WORKFLOW.md) for how these
productions map to technical task creation, automated checks, and
evaluation criteria.

The companion toolkit in this repo (`src/media_toolkit.py`,
`src/frame_pipeline.py`, `src/blender_scene.py`) packages the QA and
automation layer these productions needed: spec validation, loudness
checks, sync offset estimation, mixed-padding frame muxing, and a
JSON-driven headless Blender scene builder.

## Latest 3D scene: Simpang Lima Gumul, Kediri

City massing model built in Blender from OpenStreetMap footprints:
313 buildings, 296 road segments, parks, and procedural palm and
shade trees. The monument and four Ganesha statues are modelled
procedurally in code. The 23 second video at 1920x1080 and 30 fps is
one continuous camera shot: orbit, approach, through the monument
arch, then a slow pullback, with SFX faded in and out. It was
rendered with Blender Cycles on a cloud T4 in six chunks. The final
pullback was extended with ffmpeg motion interpolation from the
rendered frames after cloud T4 capacity was unavailable, so that
tail is not a native Blender re-render. Building heights are
estimates. The source data has no height tags for this area, so
heights come from footprint size and building type. Facades are
flat, with no windows. Map data © OpenStreetMap contributors,
licensed ODbL (openstreetmap.org/copyright), fetched 26 December 2026
via the Overpass API.

<video controls preload="metadata" width="640" poster="https://raw.githubusercontent.com/saltudio/media-programmer-portfolio/main/assets/simpang-lima-gumul.jpg" src="https://saltudio.github.io/media-programmer-portfolio/assets/simpang-lima-gumul-smooth-tail.mp4"></video>

[![Simpang Lima Gumul, Kediri](assets/simpang-lima-gumul.jpg)](https://saltudio.github.io/media-programmer-portfolio/)

## 3D scene preview: Bentang Jawa road bike

Blender mountain scene with PBR texture sets, procedural rider and road.
The video is a 7 second camera preview: a smooth ease in-out orbit and
pull back around the rider, 720x1280 at 30 fps, rendered with Blender
Cycles on a cloud T4 in three chunks. The rider is static in this
preview. It is a scene preview, not a finished film.

[Watch / download preview](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/bentang-jawa-preview.mp4)

![Bentang Jawa road bike](assets/bentang-jawa-road-bike.jpg)

## Selected productions

| Project | Output | Video | Technique |
| --- | --- | --- | --- |
| Rajab Qadha 3D story | 1080x1920, 30 fps, 55.4 s | [Watch / download](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/rajab-qadha-3d-story.mp4) | Blender Cycles with denoiser, chunked L4 render, procedural 3D characters, caption automation |
| Dirty Latte product film | 1080x1920, 30 fps, 51.4 s | [Watch / download](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/dirty-latte-product-film.mp4) | Blender 3D product scenes, 1542 frames rendered in T4 chunks with per-chunk download, ffmpeg mux |
| El Nino Indonesia explainer | 1080x1920, 30 fps, 42.5 s | [Watch / download](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/el-nino-indonesia-explainer.mp4) | Blender 3D geo explainer, chunked render, data-driven on-screen figures |
| WhatsApp Down news explainer | 1080x1920, 30 fps, 57.4 s | [Watch / download](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/whatsapp-down-news-explainer.mp4) | Scene-sheet-first Blender reconstruction, chunked render, caption timing |
| Amran voxel explainer | 1080x1920, 30 fps, 60.0 s | [Watch / download](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/amran-voxel-explainer.mp4) | Voxel-style Blender world generated in code, Cycles with denoiser, segment renders |
| Kawin Tangkap Sumba explainer | 1080x1920, 30 fps, 61.5 s | [Watch / download](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/kawin-tangkap-sumba-explainer.mp4) | Voxel diorama scenes, T4 chunk render, voiceover-driven timing |
| Tambang Pongkor mine documentary | 1080x1920, 30 fps, 82.7 s | [Watch / download](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/tambang-pongkor-mine-documentary.mp4) | 3D geo-documentary, sharded render segments, overlay panels kept off the key visual |
| Sejarah Kediri 3D world | 1080x1920, 30 fps, 65.7 s | [Watch / download](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/sejarah-kediri-3d-world.mp4) | Procedural 3D city world in Blender, Eevee and Cycles probes on cloud GPU |

## Preview stills, click to watch

### Rajab Qadha 3D story
<video controls preload="metadata" width="360" poster="https://raw.githubusercontent.com/saltudio/media-programmer-portfolio/main/assets/rajab-qadha.jpg" src="https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/rajab-qadha-3d-story.mp4"></video>

[![Rajab Qadha](assets/rajab-qadha.jpg)](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/rajab-qadha-3d-story.mp4)

### Dirty Latte product film
<video controls preload="metadata" width="360" poster="https://raw.githubusercontent.com/saltudio/media-programmer-portfolio/main/assets/dirty-latte.jpg" src="https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/dirty-latte-product-film.mp4"></video>

[![Dirty Latte](assets/dirty-latte.jpg)](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/dirty-latte-product-film.mp4)

### El Nino Indonesia explainer
<video controls preload="metadata" width="360" poster="https://raw.githubusercontent.com/saltudio/media-programmer-portfolio/main/assets/el-nino-indonesia.jpg" src="https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/el-nino-indonesia-explainer.mp4"></video>

[![El Nino Indonesia](assets/el-nino-indonesia.jpg)](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/el-nino-indonesia-explainer.mp4)

### WhatsApp Down news explainer
<video controls preload="metadata" width="360" poster="https://raw.githubusercontent.com/saltudio/media-programmer-portfolio/main/assets/whatsapp-down.jpg" src="https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/whatsapp-down-news-explainer.mp4"></video>

[![WhatsApp Down](assets/whatsapp-down.jpg)](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/whatsapp-down-news-explainer.mp4)

### Amran voxel explainer
<video controls preload="metadata" width="360" poster="https://raw.githubusercontent.com/saltudio/media-programmer-portfolio/main/assets/amran-voxel.jpg" src="https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/amran-voxel-explainer.mp4"></video>

[![Amran voxel](assets/amran-voxel.jpg)](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/amran-voxel-explainer.mp4)

### Kawin Tangkap Sumba explainer
<video controls preload="metadata" width="360" poster="https://raw.githubusercontent.com/saltudio/media-programmer-portfolio/main/assets/kawin-tangkap-sumba.jpg" src="https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/kawin-tangkap-sumba-explainer.mp4"></video>

[![Kawin Tangkap Sumba](assets/kawin-tangkap-sumba.jpg)](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/kawin-tangkap-sumba-explainer.mp4)

### Tambang Pongkor mine documentary
<video controls preload="metadata" width="360" poster="https://raw.githubusercontent.com/saltudio/media-programmer-portfolio/main/assets/tambang-pongkor.jpg" src="https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/tambang-pongkor-mine-documentary.mp4"></video>

[![Tambang Pongkor](assets/tambang-pongkor.jpg)](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/tambang-pongkor-mine-documentary.mp4)

### Sejarah Kediri 3D world
<video controls preload="metadata" width="360" poster="https://raw.githubusercontent.com/saltudio/media-programmer-portfolio/main/assets/sejarah-kediri.jpg" src="https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/sejarah-kediri-3d-world.mp4"></video>

[![Sejarah Kediri](assets/sejarah-kediri.jpg)](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/sejarah-kediri-3d-world.mp4)

## Three.js and WebGL 3D

Real-time 3D scenes built with Three.js and React Three Fiber inside
Remotion, rendered frame by frame to vertical video. Selected work only.

| Project | Output | Video | Technique |
| --- | --- | --- | --- |
| Badak Jawa relocation explainer | 1080x1920, 30 fps, 60.0 s | [Watch / download](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/badak-jawa-threejs.mp4) | Three.js rhino scene and Java map in code, React Three Fiber canvas, Remotion timing |
| Ujung Kulon explainer | 1080x1920, 30 fps, 60.0 s | [Watch / download](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/ujung-kulon-threejs.mp4) | Three.js environment scenes, camera moves per scene, caption automation |
| Wiretap 3D short | 540x960, 60 fps, 60.0 s | [Watch / download](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/wiretap-3d-threejs.mp4) | Three.js 3D short at 60 fps, frame-driven animation, ffmpeg mux |

### Badak Jawa relocation explainer
[![Badak Jawa Three.js](assets/badak-jawa-threejs.jpg)](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/badak-jawa-threejs.mp4)

### Ujung Kulon explainer
[![Ujung Kulon Three.js](assets/ujung-kulon-threejs.jpg)](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/ujung-kulon-threejs.mp4)

### Wiretap 3D short
[![Wiretap 3D Three.js](assets/wiretap-3d-threejs.jpg)](https://github.com/saltudio/media-programmer-portfolio/releases/download/portfolio-videos-v1/wiretap-3d-threejs.mp4)

## Open source: lyric motion template

[lyric-motion-template](https://github.com/saltudio/lyric-motion-template)
is the cleaned motion system from production lyric videos, published MIT:
timed lyric lines with typing reveal and word highlight capped at two
lines, an easing kit, and camera relay moves. It ships no song lyrics, no
audio, and no third-party code. Scene artwork from production videos is
not included.

## Criteria, in order

### 1. Create technical tasks based on realistic audio, video, graphics, 3D or animation workflows

[WORKFLOW.md](WORKFLOW.md) section 1. Task specs are written from real
production failure modes, with acceptance criteria a script can check.

### 2. Develop scripts, tools, pipelines, reference solutions and automated checks

The productions above run on procedural Blender Python, chunked GPU
rendering, ffmpeg muxing, and caption timing. The reusable layer is in
this repo: `src/media_toolkit.py`, `src/frame_pipeline.py`,
`src/blender_scene.py`, with automated checks for spec, loudness, sync,
and scene cuts.

### 3. Evaluate generated code, processed media and technical deliverables

[WORKFLOW.md](WORKFLOW.md) section 3. Output is run and measured against
the task spec, one criterion at a time.

### 4. Identify problems involving media formats, quality, synchronization, performance, rendering, reproducibility or pipeline integration

[WORKFLOW.md](WORKFLOW.md) section 4 lists the check for each area.
Resolution and duration in the table above were verified by ffprobe
before the videos were uploaded.

### 5. Public proof of skill

- GitHub repository with media tools: this repo.
- Public portfolio and documentation: the
  [playable portfolio page](https://saltudio.github.io/media-programmer-portfolio/),
  this file, and [WORKFLOW.md](WORKFLOW.md).
- 3D and rendering projects: the eight Blender productions above, three
  Three.js and WebGL productions, plus the Simpang Lima Gumul city model
  and the Bentang Jawa Blender scene.
- Blender tool: `src/blender_scene.py`. FFmpeg project:
  `src/media_toolkit.py` and `src/frame_pipeline.py`.
- Open-source contribution: [lyric-motion-template](https://github.com/saltudio/lyric-motion-template),
  MIT, timed lyric lines, easing kit, camera relay. No lyrics, no audio,
  no third-party code.
- Not claimed: tools or plugins for Maya, Houdini, Unreal Engine, Unity,
  Adobe products, or DaVinci Resolve. OpenCV, digital signal processing,
  or shader projects.

### 6. Preferred qualifications

Substantive tool and automated workflow in `src/`. Python throughout.
Reproducible checks: 9 tests with generated media and known answers.

## Pipeline patterns used across projects

- **Procedural 3D in Python.** Scenes, characters, materials, cameras and
  keyframes are generated by Blender Python scripts, not hand-modeled, so a
  scene can be rebuilt, re-parameterized and re-rendered reproducibly.
- **Chunked cloud GPU rendering.** Long renders are split into frame
  segments rendered on cloud GPUs (T4 and L4 class). Segments are pulled
  down as they finish, never only at the end, so a dead session loses at
  most one segment.
- **Frame pipeline and muxing.** Rendered frame sequences, including
  Remotion output with mixed zero padding (`frame_00.png`, `frame_512.png`),
  are staged with uniform names, checked for missing indices, then muxed
  with voiceover and music by ffmpeg.
- **Caption automation.** Word-level caption timing with type-and-highlight
  animation, capped at two lines, driven from voiceover timing data.
- **Objective QA.** ffprobe spec checks (resolution, fps, duration),
  contact sheets for visual review, loudness measurement, and frame checks
  before delivery. The toolkit in this repo automates these checks.

## Honest limits

- `src/blender_scene.py` in this repo is verified by syntax check and
  dry-run scene plan on a machine without Blender. The production renders
  above were made with project-specific Blender Python scripts on cloud
  GPUs, which are not published here.
- Characters in these productions are procedural and stylized. They are not
  photoreal scanned humans.
- Bentang Jawa is a camera preview of the finished scene, not a finished
  film. The rider does not pedal in the preview.
- Stills are frames from the real final files, downscaled to 480 px wide.
