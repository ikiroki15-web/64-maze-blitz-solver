# 64-Maze Blitz: Fastest Python Solver

[![make.fun](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/ikiroki15-web/64-maze-blitz-solver/rank.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/ikiroki15-web/64-maze-blitz-solver/reward.svg)](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

Entry for the [64-Maze Blitz: Fastest Python Solver Wins](https://make.fun/c/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142) bounty on make.fun.

## What it does

`main.py` reads one batch of mazes from `/input/<id>.in` and writes one
answer per maze to `/output/<id>.out`: the fewest 4-direction steps from
`S` to `E`, or `-1` when `E` cannot be reached. Python 3.13, standard
library only, no network.

## How it is fast

Two searches, picked per maze by how open it is:

- **Open mazes** (at least 60% open cells) run a whole-grid bitset
  breadth-first search: the maze is one big integer, one bit per cell,
  so a whole layer is a few shifts and ANDs done in C. A layer cap
  (300) bounds the waste; a maze that outruns the cap falls back to
  the flat search.
- **Denser mazes** run a plain breadth-first search from `S` over a
  flat grid padded with walls, so no bounds check is ever needed,
  stopping the moment `E` is reached.

On the kit's practice test (40 mazes, ~212,000 cells) the solver takes
about 15 ms of CPU, and the largest legal batch (64 mazes of 120x120)
about 40 ms — comfortably inside the 0.75 s cap per test.

## License

MIT — see [LICENSE](LICENSE).
