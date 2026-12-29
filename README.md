# One More Cursor

The story of the design company Figma, painted scene by scene. A paper cursor flies from the headquarters in San Francisco through the idea, the hard years, the launch, Config, the awards, the deal that never closed and the opening bell, up to today.

A personal fan project. It is not made, sponsored or endorsed by Figma. Every fact is in [SOURCES.md](SOURCES.md).

## Run it

```bash
python3 serve.py
```

Then open http://127.0.0.1:8774. There is no build step.

## How it works

- `plan.js` says how long each scene lasts, where the camera looks and where the cursor flies.
- `main.js` works out every frame from one number, the scroll position, smoothed by a spring. Only the scenes near the reader keep their pictures loaded.
- `flight.js` draws the cursor and its friends, `weather.js` the rain and confetti, `water.js` the pool.
- `nav.js` and `dock.css` are the bar at the bottom.
- `tools/` makes the paintings: Blender scenes in Python, then a brush and paper grain in `paint.py`.
- With reduced motion switched on, the camera, the fog and the weather stay still.
