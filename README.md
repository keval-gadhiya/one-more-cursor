# One More Cursor

The story of the design company Figma, painted scene by scene. You scroll from its headquarters in San Francisco, through the fog, to the two founders at a table, and on from there.

A personal fan project. It is not made, sponsored or endorsed by Figma. Every fact and quote is in [SOURCES.md](SOURCES.md).

**Ready:** the headquarters, the founders and the idea. **Next:** the hard years.

## Run it

```bash
python3 serve.py
```

Then open http://127.0.0.1:8774. There is no build step.

## How it works

- `main.js` works out every frame from one number, the scroll position, smoothed by a spring. Only the scenes near the reader keep their pictures loaded.
- `tools/` makes the paintings: Blender scenes in Python, people drawn as paths, then a brush and paper grain in `paint.py`.
- With reduced motion switched on, the camera, the fog and the faces stay still.
