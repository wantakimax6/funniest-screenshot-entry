# Funniest Screenshot On Your Phone — entry

Entry for the make.fun bounty
[Funniest Screenshot On Your Phone](https://make.fun/bounty/u-mfnakmal-funniest-screenshot-on-your-phone-69321c41).

## What this entry is

`main.ts` writes one image to `$MAKEFUN_OUTPUT_DIR/entry.png` (or
`/output/entry.png`): a 576×1024 WhatsApp-style chat screen, drawn from
scratch by the bundled `render.py` (PIL).

The chat: Aldi texts "guys, I just got fired" — his boss caught him
sleeping at work — "yeah... he woke me up and everything."

**Honest note:** this image is a rendered illustration made by this
program. It is not a real phone screenshot, and nothing in this entry
claims that it is.

## How it runs

```sh
node main.ts
```

`main.ts` first runs `render.py` with `python3` to draw the image fresh.
If python3/PIL is unavailable in the sandbox, it falls back to copying
the bundled `entry.png` asset (rendered by the same `render.py` during
the build session). Either way it verifies the result against the
bounty gate: a whole PNG, at most 1 MiB and at most 1024×1024 pixels
(verified: 576×1024, 46,336 bytes).

## Files

- `main.ts` — entrypoint: renders (or copies) the image and verifies it.
- `render.py` — draws the chat screen with PIL.
- `entry.png` — fallback asset, rendered by `render.py`.
- `package.json` — marks the package as an ES module.
- `LICENSE` — MIT.
