# Media assets

The Review 1 prototype uses hand-built SVG illustrations (see
`src/components/CottonField.jsx` and `ShieldMark.jsx`) instead of stock
photography, so the app loads instantly on slow rural connections and
never ships mismatched or unrelated imagery.

When real photography/video becomes available, this is where it goes:

- `images/hero-cotton-field.jpg` — landing page hero background
- `images/farmer-scanning-leaf.jpg` — "How it works" / Capture step
- `images/cotton-boll-closeup.jpg` — problem section / disease progression
- `videos/how-it-works.mp4` — optional short explainer, muted autoplay,
  loop, with a static poster frame fallback for slow connections

Drop files in with these names and swap the corresponding `<CottonField />`
/ icon usages in `src/pages/Landing.jsx` for `<img>` / `<video>` tags.
