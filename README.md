# Drift

**Could a vein replace the test tube?** A one-minute film about a proposed way to measure LDL-C and HDL-C through intact skin.

**Design and production by OpenAI Codex** · Persistent mode · 2-hour budget

[@simonmesmith](https://github.com/simonmesmith) set the brief and the two-hour time budget, identifying the model as **GPT-6.3 Astra**. Codex researched the measurement approach, designed the scanner, built the CAD and 3D models, wrote the simulation and interactive demos, and documented the scientific limits. Codex also scripted, animated, edited and checked the film, using OpenAI Sound for narration, music and effects.

[Watch the captioned film](masters/Drift.mp4) · [Explore the scanner](masters/Drift-3D.html) · [Try the phone](masters/Drift-Phone.html) · [Read the design brief](science/Drift-Design.pdf)

![The concept scanner on a pale green background](design/stills/Hero.png)

**Research concept.** No physical scanner or clinically validated assay exists in this project. Two minutes and laboratory-level accuracy are design targets. The signals, results and histories in the film are illustrations. The instrument would withhold ambiguous readings. ApoB would require separate validation.

## Start here

Extract the whole folder before editing. Keep the relative paths intact. Make changes in a copy. You can view the movie, read the PDF, try the three browser demos and edit in Blender without installing Python dependencies.

| What you want to do | Open this file |
|---|---|
| Post the captioned 60-second cut | [masters/Drift.mp4](masters/Drift.mp4) |
| Get the cover, suggested post and description | [design/Cover.jpg](design/Cover.jpg) and [film/Sharing.txt](film/Sharing.txt) |
| Review the spoken words or add subtitles to a clean cut | [film/Transcript.txt](film/Transcript.txt) and [film/Drift.srt](film/Drift.srt) |
| Change the cut, captions or audio balance | [film/Drift-Edit.blend](film/Drift-Edit.blend) |
| Edit the product, phone, veins or particle scenes | [model/Drift.blend](model/Drift.blend) |
| Import the scanner into another 3D application | [design/Drift.glb](design/Drift.glb) |
| Change the mechanical form and dimensions | [design/Drift-Form.step](design/Drift-Form.step) and [design/enclosure.py](design/enclosure.py) |
| Find the product stills | [design/stills](design/stills/) |
| Inspect the assumptions, stress tests and next experiments | [science/Bench-notes.md](science/Bench-notes.md) and [science/model.py](science/model.py) |

## The cut

The master is 1080 × 1350, 4:5, 30 progressive frames per second, 1,800 frames, H.264 High with 48 kHz stereo AAC. Open captions keep the story legible during muted playback. A clean version with the same graphic titles and audio is also supplied separately as Drift-clean.mp4. Leave the research and simulation labels visible in recuts.

The Blender 4.3.2 edit opens on the scanner reveal. Press Home over the sequencer to fit the strips and use Shift + Left Arrow to return to frame 1. The 14 shots have markers. The shaded text boxes use Blender's native title strips. The published master uses the precise typography in `render/titles.py`.

| Channel | Contents | Initial state |
|---|---|---|
| 1 | [Plates.mp4](film/Plates.mp4), the continuous image layer before explanatory graphics | Muted |
| 2 | Fourteen cuts from the silent [Picture.mp4](film/Picture.mp4), with graphic titles | Active |
| 3 | Twenty-five editable text strips | Active |
| 4–6 | Narration, music and effects, each aligned to frame 1 | Muted |
| 7 | Final stereo mix | Active |

For a remix, mute strip 7 and unmute the three sound strips on channels 4–6. For an edit without captions, mute channel 3. For plates alone, mute 2 and 3 and unmute the strip on 1. The phone display and physical product lettering are part of the photographed scene. Shot 06 uses a background plate and graphics drawn in code. Render Animation writes a recut to `masters`.

For a clean, narrated copy with no change to the picture encoding, run the following from this folder using FFmpeg.

```sh
ffmpeg -i film/Picture.mp4 -i audio/Mix.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart masters/Drift-clean.mp4
```

The original narration, music and sound effects were generated using OpenAI Sound. The source voice and score are edited on a 64-second working timeline. Use `Voice-60.wav`, `Music-60.wav` and `Foley-60.wav` when changing the finished cut. All three files are 24-bit PCM and sum to `Mix.wav` when the mono voice is copied equally to both channels. To regenerate the audio from source, run `python3 film/master_audio.py` followed by `python3 film/effects.py`. The intermediate Mix64.wav is created on demand.

## The 3D scenes

In [Drift.blend](model/Drift.blend), use the Scene menu at the top of Blender. The assembly is scene 00, with 218 named product parts. Toggle collection visibility to expose the magnetic assembly or sensor head. Scene 00b is the phone with a packed sample display. Scene 00c contains independently scaled carriers, cholesterol and a red cell. Thirteen further scenes use linked model instances, materials, lights, camera animation and object keyframes. Shot 06 is the vector subtraction diagram.

Edits to a linked mesh propagate to the scenes that use it. To work on only one instance, select it, choose Object → Apply → Make Instances Real and make local mesh data single-user. Set the active scene and render a replacement sequence. Bring that result into the corresponding shot in the sequencer. The Blender scenes use Cycles lighting. The final film used the same mesh data with custom lighting, depth effects, particle effects and animated display artwork in the supplied CPU renderer. Renders from Blender will therefore differ. A change saved in Blender is independent of the Python model generators.

The GLB is a grouped, metre-scale interchange file with individual part origins. The STEP file is a separate, simplified form study of 37 named solids in millimetres. The nominal 352 × 224 × 290 mm shell excludes the projecting slide and base. The [interference report](design/Interference-check.txt) covers the ideal solids only. The model has no working magnet, active gradient hardware, cooling design, tolerance analysis or medical safety certification. Do not build it for use on people.

## Interactive studies

Open each file in `masters` with a recent web browser. The three HTML files contain their own fonts, artwork and scripts. They need no account or network requests. Some preview panes disable active HTML. Save the file and open it directly in a full browser.

- Try [the numerical experiment](masters/Drift-Experiment.html) to see how a change in particle size, flow or plasma fraction affects a simplified diffusion-only fit. Its editable source is [experiment.template.html](science/experiment.template.html) and its inputs come from the bundled model.
- In [the scanner viewer](masters/Drift-3D.html), drag to orbit, pinch or scroll to zoom and use the three views or separation slider. Keyboard controls include the arrows, plus, minus and Home on the canvas. The 3D view needs WebGL 2 and support for gzip decompression streams. The simplified geometry used during movement returns to full detail at rest.
- In [the phone demo](masters/Drift-Phone.html), tap a month or use the arrows, switch units and change the time window. Choose a steady or unstable demo scan. Each four-second animation represents the proposed two-minute workflow. A rejected example adds no values. Reset restores January through June. Where available, browser storage remembers only the number of simulated months.
- Review the fictional data before downloading a one-page report or opening the device share menu in supported browsers. Nothing is sent automatically. This demo has no sensor, Bluetooth connection or patient records.
- The editable phone source is [app/index.html](app/index.html). The film's screen artwork comes from [render/phone.py](render/phone.py). The model viewer is built from [design/viewer.template.html](design/viewer.template.html) and the mesh data. Run `python3 design/package_viewer.py` to rebuild the three portable HTML files and the GLB.

## Rebuild a layer

Examples assume a terminal inside the extracted Drift folder. Scripts overwrite their generated files in the working copy. Use the project files directly for ordinary editing.

### Titles and captions

The compositor requires Python 3.12, NumPy, SciPy, OpenCV, skia-python and FFmpeg with libx264 and AAC. The supplied [requirements](requirements.txt) list the versions used, including additional dependencies for model editing, sound and PDF generation. The published film was finished from original image frames. A fresh encode from the supplied high-quality H.264 plates will differ slightly in compression.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 render/finish.py --preview-count 30 --output work/first-second
python3 render/finish.py --output work/new-cut
```

Edit [film/captions.json](film/captions.json) for cue times and words. Edit [render/titles.py](render/titles.py) for the lettering, spectrum, subtraction graphic and diagram labels. The preview command creates a silent one-second check. A full run creates both cuts, rewrites the silent Picture.mp4 used by Blender and refreshes the SRT. It does not automatically overwrite native caption strips previously edited in Blender. To regenerate the entire edit project from the JSON files, use the following command in a working copy.

```sh
blender -b --factory-startup --python-exit-code 1 -P film/timeline.py
```

### Geometry and motion

All meshes and baked vertex occlusion arrays needed for rendering are included. The optional native renderer was tested on Linux x86-64 with a C++17 compiler supporting OpenMP, Python development headers, pybind11 and Embree 4 with matching headers and shared library. If needed set EMBREE_INCLUDE_DIR to the directory containing embree4/ and EMBREE_LIBRARY_DIR to the directory containing libembree4.so.4.

```sh
bash render/build.sh
python3 render/plates.py --only 1 6 12 16 27 32 39 42 47 54 58 --width 432 --samples 2 --folder work/test
```

The generator files are `device.py`, `arm.py`, `biology.py` and `phone.py`. After a change, use `python3 render/rebuild.py device`, substituting `arm`, `biology`, `phone` or `all` as needed. This regenerates meshes and occlusion. Rendering new frames from the unchanged assets needs no rebuild. [choreography.py](render/choreography.py) controls shots and poses. [photography.py](render/photography.py) controls camera and optical effects. [optics.cpp](render/optics.cpp) contains the shaders and ray tracing interface. A full render produces 1,800 PNGs at 1080 × 1350. Reserve several GB of free space.

```sh
python3 render/plates.py --overwrite
python3 render/finish.py --frames work/plates --store-plates --output work/new-cut
python3 render/stills.py
```

To make a new Blender library from the authored meshes and blocking, run these commands. They replace the generated shot list and model file.

```sh
python3 render/export_story.py
blender -b --factory-startup --python-exit-code 1 -P render/blender_scene.py
```

### Measurements and references

Run `python3 science/model.py` for the analytical checks and `python3 science/design_note.py` for the illustrated PDF. The latter needs ReportLab and the supplied stills. The chart is generated from the model. The explanatory copy is authored by hand and must be reviewed if inputs change. The seven linked sources are on page 6. For the mechanical assembly use `python3 design/enclosure.py --clash-report` in an environment with CadQuery 2.7.0.

The biological surfaces are illustrative. The ball-and-stick cholesterol model uses the [computed conformer for PubChem CID 5997](https://pubchem.ncbi.nlm.nih.gov/compound/5997). Instrument Sans, Instrument Serif, Manrope and IBM Plex Mono are bundled with their SIL Open Font License notices in [fonts](fonts/).

The SHA-256 manifest records the distributed files. From this folder on Linux, `sha256sum --check SHA256SUMS` verifies the initial extraction before edits.
