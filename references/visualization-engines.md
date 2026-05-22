# Visualization Engines

Use this as engine inspiration, not a style template. Pick the cheapest engine that shows the cognitive change truthfully.

## Engine Suggestions

| Visual job | Good options |
|---|---|
| Formula, graph, vector field, geometry proof | `manim` |
| Algorithm, UI state, system flow, code concept | `motion_canvas`, `manim` |
| Engineering mechanism, geometry, material, camera orbit | `blender` |
| Lightweight 3D, particles, fields, browser preview | `threejs` |
| Simple comparison, list, static diagram | `manim`, `imagegen`, `hybrid_layered` |
| Cover, analogy art, mood, non-measured image | `imagegen` |
| Screenshot, source video, experiment footage | `real_evidence` |
| Code over evidence or generated art | `hybrid_layered` |

Remotion is not allowed for new animation or semantic motion. HTML/CSS/browser frontend scenes and `html2d` are also not allowed as the visualization layer for new explanatory scenes. Use `manim` for precise 2D math/vector/geometry scenes and `motion_canvas` only for timeline-heavy code animation that is not a frontend page.

## Render Expectations

Code-rendered scenes usually declare:

```json
{
  "id": "s01",
  "visual_owner": "sidecar-code",
  "visual_engine": "manim",
  "cognitive_change": "what the viewer understands",
  "visual_source": {"kind": "manim", "path": "visuals/manim/s01.py", "provenance": "episode-specific source"},
  "render_command": {
    "executable": "C:\\Users\\Clr\\.cache\\video-maker\\manim-venv\\Scripts\\manim.exe",
    "args": ["-qk", "{root}\\visuals\\manim\\s01.py", "Scene01", "-o", "{root}\\renders\\s01.mp4"]
  },
  "render_output": "renders/s01.mp4",
  "sample_frames": [{"time": 2.0, "must_show": ["main label", "state change"]}],
  "motion": {"required": true, "events": [], "sync_evidence": []}
}
```

## Review Questions

- Does the visual carry the explanation, or only decorate narration?
- Is the source/provenance clear enough to rerender or audit?
- For exact claims, are labels, arrows, formulas, or measurements controlled by code or real evidence?
- For motion scenes, can the viewer see the conceptual state change rather than just pan/zoom/fade?
