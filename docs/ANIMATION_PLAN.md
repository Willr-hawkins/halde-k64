# Halde K64 — Animation plan

All motion on the site follows one small system so it feels like one product.
The CSS tokens live in `tailwind/input.css` (`@theme`, "Motion"); the JavaScript
equivalents live in `static/js/k64/motion.js`. Change a value in one place and
it changes everywhere.

## Curves

| Name | Value | Used for |
| --- | --- | --- |
| `--ease-out` | `cubic-bezier(0.2, 0.7, 0.2, 1)` | Almost everything: things arriving, responding to a click, settling. Fast start, soft landing. The default for every `transition-*` class. |
| `--ease-in-out` | `cubic-bezier(0.65, 0, 0.35, 1)` | Motion scrubbed by scroll, where a part is leaving and arriving at once (the exploded view). |
| `easeOut()` in JS | cubic out | The JS twin of `--ease-out` (hero rise). |
| `ease()` in JS | cubic in-out | The JS twin of `--ease-in-out` (exploded parts). |

## Durations

Four steps, nothing in between:

| Step | Time | Used for |
| --- | --- | --- |
| fast | 200 ms | Hover and press on every link, button, swatch and chip (the default transition duration). |
| state | 300 ms | Something changing state in place: the active part card's border. |
| move | 500 ms | Something travelling across the screen: the dial thumb, page-to-page view transitions. |
| enter | 700 ms | Something appearing for the first time: hero text rising in, the hero grinder rising in, 3D canvases fading in over their posters. |

Staggered entrances step by **100 ms** (hero: 0, 100, 200, 300 ms).

## Following and settling (JS)

Things that chase a moving target use `damp()` with a named speed instead of a
duration, so they feel the same at any frame rate:

| Constant | Speed | Used for |
| --- | --- | --- |
| `FOLLOW` | 8 | Following scroll (exploded view), finish colour changes, the dev lab. Responsive but never jumpy. |
| `DRIFT` | 4 | The hero grinder leaning towards the pointer. Deliberately lazy, so it feels heavy. |

The grind particles use `spring()` (stiffness 170, damping 16): the one place
with a slight overshoot, because grounds settling should feel physical.

Ambient motion is slow on purpose: the hero grinder makes one turn every
75 seconds, and the grounds drift gently.

## Hover and press

- **Every link and button** eases its colour changes over 200 ms and dips to
  75% opacity while pressed (a base style in `input.css`, so nothing can be
  missed).
- **Pill buttons, swatches and chips** carry the `press` utility instead: a
  quick squeeze to 96% while held, colour changes unchanged.
- Hover always changes colour, border or ring. Nothing moves on hover.

## Reduced motion

With `prefers-reduced-motion: reduce`:

- No hero rise, no text rise, no spin, no pointer tilt, no grounds drift or spring.
- The exploded view shows the grinder fully apart, with every label.
- No smooth scrolling and no page-to-page view transitions.
- Press feedback keeps the colour change but drops the squeeze.

Colour fades (hover, the active card) stay, because they don't move anything.