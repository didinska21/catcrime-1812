# Chin Up Beside 1 Toppled Pot, 7 Soil Pawprints and a Flower on One Ear

[![make.fun](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![rank](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/didinska21/catcrime-1812/rank.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![reward](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/didinska21/catcrime-1812/reward.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)

A wordless comic illustration: a tuxedo cat sits proudly on patio
tiles, chin lifted and amber eyes cast innocently skyward, one paw
resting proprietorially on the rim of the flowerpot it has just
overturned. Soil fans across the tiles, the plant sprawls with its
flowers, terracotta shards lie scattered, seven soil pawprints trail
through the mess -- and one pink flower has landed on the cat's ear.
No caption, no lettering, no speech bubbles: the picture carries the
joke alone.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024x1024). Pure Python standard library:
the scene is drawn shape by shape at twice final size, box-downsampled
for smooth edges, and PNG-encoded with zlib. Deterministic -- two runs
produce byte-identical output. No AI image generators, no external
assets.

## Scene notes

Garden fence and flowering bushes behind, butterflies overhead, two
leaves still falling through the air -- the crime happened seconds
ago, and the culprit is posing for a portrait beside it. The gag is
staged to read in one glance: proud chin first, toppled pot second,
pawprint trail last.
