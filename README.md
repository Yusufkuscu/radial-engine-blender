# Radial engine in Blender, built with code

![Cutaway of a 9-cylinder radial engine](docs/cover.jpg)

A working 9-cylinder radial aircraft engine, modeled and animated entirely in Python for Blender. It is based on the Pratt & Whitney R-1340 Wasp. One crank angle drives every moving part: master rod, link rods, pistons, cam ring, tappets, pushrods, rockers and valves.

The code was written by Claude Opus 5.6. No hand modeling, no AI video.

![The engine running](docs/running.gif)

![Exploded view](docs/exploded.jpg)

**[Watch the film (21 s, with sound)](docs/film.mp4)**

## Quick start

Just want to look? Open [`blend/wasp_film.blend`](blend/wasp_film.blend) in Blender 5.3 and press play.

To build it from code:

```bash
pip install -r requirements.txt
python src/export.py
```

This writes `blend/wasp_film.blend`. No `bpy` package for your Python version? Use Blender itself:

```bash
blender -b -P src/export.py
```

Render all 504 frames to `output/frames/`:

```bash
blender -b blend/wasp_film.blend -a
```

Set your GPU in Blender's preferences first. The film took about 2 hours on an Apple Silicon Mac at 1080p. Finished frames are skipped, so you can stop and resume.

## Is the mechanism right?

```bash
python src/kinematics.py          # displacement, firing order, stroke, clearances
python src/verify_collisions.py   # mesh collision test, 120 poses over two crank turns
python src/verify_joints.py       # joint gaps, plus a deliberately broken engine
```

| Check | Result |
|---|---|
| Displacement | 1343.8 in³, same as the documented figure |
| Firing order | 1-3-5-7-9-2-4-6-8 |
| Compression ratio | 6.00 to 6.03 across all cylinders |
| Colliding parts | none, outside the joints that are meant to touch |
| Pinned joints and pushrod ends | gaps under 0.0001 in |
| Cam to tappet | within 0.015 in |

The last script breaks the engine on purpose, to show that the collision test does catch faults.

## What is documented and what is estimated

| From sources | Estimated |
|---|---|
| Bore and stroke, 5.75 in each | Master rod length, 12.0 in |
| Compression ratio, 6:1 | Knuckle pin circle radius |
| One master rod with eight link rods | Valve angles, lift and timing |
| Master rod in cylinder 5 | Cam ring diameter and lobe shape |
| Cam at 1/8 crank speed, opposite direction | Outer shapes, simplified |
| Firing order | |

This is a working model, not a replica. Do not use it for maintenance or manufacturing. If you have the overhaul manual (P/N 123440), corrections are very welcome: the estimates are marked `ESTIMATE` in [`src/kinematics.py`](src/kinematics.py) and [`src/engine.py`](src/engine.py).

## Files

| File | What it does |
|---|---|
| `src/kinematics.py` | The math: bore, stroke, rods, timing and firing order |
| `src/engine.py` | Core parts, materials and `pose(theta)` |
| `src/exterior.py` | Nose case, front cylinder halves, propeller, blower |
| `src/film.py` | Shots, camera, lighting, explode and close animation |
| `src/export.py` | Bakes everything into one `.blend` |
| `src/sound.py` | Engine thumps timed to the real firing moments |

## Sources

- [Aircraft Engine Historical Society: P&W Wasp (R-1340)](https://www.enginehistory.org/Piston/P&W/R-1340/r-1340.shtml)
- [Pratt & Whitney Wasp manual (scan)](https://idoc.pub/documents/pratt-whitney-wasp-manualpdf-reljd5xp7dl1)
- [Covington Aircraft: R-1340 valve adjustment](http://blog.covingtonaircraft.com/2015/09/02/the-100-hour-radial-engine-annual-inspection-series-valve-adjustments/)

## License

The code and the `.blend` file are [MIT](LICENSE). The film and images in `docs/` are not covered by that license. The film's music and engine sound were generated with [Blyth AI](https://blyth.ai) through its MCP server.

Not affiliated with or endorsed by Pratt & Whitney or Anthropic.
