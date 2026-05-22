# Deprecated HTML Frontend Scenes

Do not use `html2d`, HTML/CSS, React, Next, shadcn, or browser frontend pages as the visualization layer for new video-maker explanatory scenes.

This file remains only to identify and reject old patterns. Historical HTML scene files may be inspected for comparison, but new `content/visual_plan.json`, `content/segments.json`, render manifests, and sidecar commands must choose another engine.

Use `manim` for precise 2D formulas, graphs, vector fields, variables, and geometry; `motion_canvas` for timeline-heavy code animation; `blender` for 3D/engineering mechanisms; `threejs` for lightweight 3D when it is truly needed; `imagegen`, `real_evidence`, or `hybrid_layered` for their matching jobs.
