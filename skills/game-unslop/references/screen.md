# Screen a batch

Use Python 3.10+ with Pillow 9.1+ where already available. Run from the skill folder. The tool reads local files and writes JSON to standard output. Use trusted local images. Keep outputs outside imported asset directories.

```
python -B scripts/screen.py path/to/one-family > review.json
python -B scripts/screen.py path/to/peers.json > review.json
```

Folder mode compares the PNG, JPEG and WebP files at the top level as one family. Use a manifest to separate roles, select regions or add actual placement measurements. Keep the list in physical order along the route, or in frame order for motion. Paths are relative to the manifest. Use distinct groups for captures and source art. Split different poses, art modes or distances unless testing those changes.

```json
[
  {"file":"aisle.png","group":"wall signs","rect":[12,48,320,145]},
  {"file":"aisle.png","group":"wall signs","rect":[400,48,700,145]},
  {"file":"tree-a.png","group":"north planters","x":2,"angle":90,"size":1.2},
  {"file":"tree-b.png","group":"north planters","x":4,"angle":180,"size":1.3}
]
```

Only file is required. Rect uses left, top, right and bottom pixels with exclusive right and bottom. Supply angle in degrees, x as position along a path, size in consistent units. Omit data you cannot verify. Missing or invalid files give an explicit skipped row and exit 2. Resolve gaps before claiming coverage.

- **Same pixels** catches aliases and bad captures. Reused products and shared brands often pass review.
- **Similar edges** compares a normalized 48 by 24 grayscale edge map using cosine similarity. Values from 0.91 prompt a check for recolored layouts. A shared frame can dominate. Recheck without the frame. A mirrored twin, repeated typeface or shared concept can escape this test.
- **Peer differences** use median and median absolute deviation with practical floors, starting at four peers. Span means 95th minus 5th percentile grayscale value on a 0–255 scale. Edge fraction measures coarse contrast. Foot gap and occupied height use nonzero alpha bounds on transparent assets. Ignore stray alpha or shadows until you check the visible contact point. Transparency is measured against middle gray. Separate light-on-dark signs from dark-on-light signs before interpreting brightness differences. Treat paired reversals as a design choice unless they cause glare or lost hierarchy. Whole-frame brightness cannot measure letter contrast or diagnose shading.
- **Repeating steps** look for a nonzero constant, alternating or three-step cycle across at least four ordered items and two cycles. A repeating step can be correct for tile, a synchronized mechanism or a corporate fixture. Confirm the reason. Rotation noise is a poor substitute for composition.

Indices are zero-based manifest rows. Thresholds are screening heuristics. Review the family in context even with no candidates. The script cannot read names, determine intended style, see through occlusion, measure animated sliding from one frame, or judge authorship. If unavailable, group comparable images manually and apply the same tests.
