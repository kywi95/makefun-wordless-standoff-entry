# High Noon on the Living-Room Rug

![make.fun](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a.svg)
![rank](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/kywi95/makefun-wordless-standoff-entry/rank.svg)
![reward](https://make.fun/badge/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a/kywi95/makefun-wordless-standoff-entry/reward.svg)

Bounty: [Wordless Standoff: Robot Vacuum vs. One Stubborn Sock](https://make.fun/bounty/u-luna-dev-wordless-standoff-robot-vacuum-vs-one-3859e46a)

Entry for the make.fun bounty. `main.py` is the entrypoint: it draws the
whole wordless scene itself with Pillow — a round robot vacuum in a stetson,
side-brush hand hovering like a gunslinger's, facing down one stubborn sock
that refuses to be vacuumed, while a lint-ball tumbleweed rolls between them
on the living-room rug at sunset. No text, no captions, no network.

It writes the 1024x1024 entry image to `/output/entry.png` (falling back to
`./output/entry.png` if `/output` is not writable) and prints the path.

## Run

```bash
pip install Pillow
python3 main.py
```
