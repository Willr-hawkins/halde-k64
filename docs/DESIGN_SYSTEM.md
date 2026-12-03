# Halde K64 — Design System

Quiet, confident product launch. Precise and technical, lots of dark space.
Source of truth: `static/css/input.css` (`@theme` block).

## Colour

| Token | Hex | Use | Utility example |
|---|---|---|---|
| bg | #0F0F0E | Page background | `bg-bg` |
| panel | #171715 | Panels, cards, inputs | `bg-panel` |
| line | #2A2A27 | Faint dividers, card borders | `border-line` |
| line-strong | #3A3936 | Pills, spec table top rule | `border-line-strong` |
| field | #6A6862 | Form field borders | `border-field` |
| ghost | #1D1D1B | Decorative background type only | `text-ghost` |
| ink | #EDEAE3 | Main text | `text-ink` |
| muted | #9C988F | Secondary text | `text-muted` |
| brass | #D9A55B | Accent, buttons, labels | `bg-brass`, `text-brass` |

Finish colours (Graphite, Bone, Oxide) are product data, stored on the Finish model, not tokens.

### Contrast (WCAG AA)

| Pair | Ratio |
|---|---|
| ink on bg / panel | 15.96 / 14.94 |
| muted on bg / panel | 6.67 / 6.24 |
| brass on bg / panel | 8.66 / 8.11 |
| bg text on brass button | 8.66 |
| field border on panel | 3.22 (3:1 needed for UI) |

Never put muted or brass text on line or line-strong backgrounds.

## Type

- **Archivo** (variable): weight 100–900, width 62–125%. Headings use weight 800–900 at width 112–125% (`font-stretch-[112%]`, `font-stretch-[125%]`).
- **JetBrains Mono** 400/500: labels, eyebrows, specs, data.

| Token | Size | Use |
|---|---|---|
| caption | 12px | Spec labels, dial ends |
| label | 13px | Mono eyebrows (with `tracking-label`), pills |
| small | 14px | Footer |
| nav | 15px | Nav links, buttons |
| body | 16px | Default text |
| lead | 18px | Intro paragraphs |
| spec | 20px | Spec values |
| wordmark | 22px | HALDE (with `tracking-wordmark`) |
| title | 24px | Part titles |
| dial | 40px | Grind setting name |
| heading | 36 → 60px | Section h2 |
| display | 44 → 84px | Hero h1 |
| mega | 48 → 120px | Pre-order heading |
| backdrop | 160 → 440px | Background K64 (not "ghost": that name belongs to the colour) |

## Spacing and layout

| Token | Value | Utility example |
|---|---|---|
| section-x | 24px | `px-section-x` |
| section-y | 72 → 112px | `py-section-y` |
| section-head | 48 → 72px | `mb-section-head` |
| section-gap | 40 → 56px | `gap-section-gap` |
| container page | 1240px | `max-w-page` |
| radius card | 20px | `rounded-card` |

Tailwind's default spacing scale (`p-4`, `gap-6` etc.) is still available for small gaps.

## Rules

- Mobile-first: base classes are the phone layout; `md:` / `lg:` add to it.
- Touch targets at least 44px.
- No wood, no gradient washes, no generic SaaS styling.