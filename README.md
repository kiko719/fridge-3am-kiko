# The Fridge at 3 A.M.: "...And Then the Door Opened"

[![make.fun · u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/kiko719/fridge-3am-kiko/rank.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/kiko719/fridge-3am-kiko/reward.svg)](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

Entry for the make.fun bounty
[u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
— "One Image: The Fridge at 3 A.M.".

## The scene

Inside the dark fridge at 3:00, the leftovers sit in a circle on a checkered
blanket around a candle in a jar lid, telling ghost stories. The milk carton
is the storyteller — flashlight under its chin, arms raised mid-gesture:

> ...AND THEN THE DOOR OPENED.

The cheese, egg, ketchup, pickle jar, soda can and jam jar lean in with wide
eyes, worried brows and tremble arcs; carrot and broccoli close the circle
with their backs to the viewer. One frame, one joke: the scariest story a
fridge food can tell is the door opening.

## Build

```sh
python3 -P -s main.py   # writes entry.png (1024x1024), exit 0
```

Deterministic: repeated runs produce identical bytes (56,052 bytes). No
third-party packages — the program uses only the Python standard library
(hand-rolled rasterizer + PNG encoder, no PIL) and runs in the grader
container as-is. Output goes to `$MAKEFUN_OUTPUT_DIR/entry.png` when set,
else `./entry.png`.
