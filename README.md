# Nuvio badge packs

Stream badge packs for Nuvio's **Fusion badge URLs** (Profile → Layout → Streams). Every pack has the same 49 filters and patterns (Nuvio Official packs: combo badges drawn in the official Dolby style, ordered Resolution, Visual, Source, Audio, IMAX, Special); only the look changes. Paste one link, restart Nuvio to switch.

| Pack | Look | Link |
|---|---|---|
| Tiered | Filled mono text chips, quiet suffix (`4K │ UHD`), greyscale tiers, visual right after resolution | `https://savantguarded-nuvio-badges.vercel.app/badges-tiered.json` |
| Filled | Filled mono text chips, one fill | `https://savantguarded-nuvio-badges.vercel.app/badges-filled.json` |
| Main | Logo badges, outlined | `https://savantguarded-nuvio-badges.vercel.app/badges.json` |
| Solid | kingsizew solid logos, colour tiers | `https://savantguarded-nuvio-badges.vercel.app/badges-solid.json` |
| Mono | kingsizew logos on white | `https://savantguarded-nuvio-badges.vercel.app/badges-mono.json` |
| Nuvio Official · Colorful | Official Nuvio icons, colour per tier | `https://savantguarded-nuvio-badges.vercel.app/badges-nuvio-official-colorful.json` |
| Nuvio Official · Neon | Official Nuvio icons, teal glyphs on dark chips | `https://savantguarded-nuvio-badges.vercel.app/badges-nuvio-official-neon.json` |
| Nuvio Official · Stealth | Official Nuvio icons, grey glyphs on faint chips | `https://savantguarded-nuvio-badges.vercel.app/badges-nuvio-official-stealth.json` |
| Nuvio Official · Gold | Official Nuvio icons, gold glyphs, gold outline | `https://savantguarded-nuvio-badges.vercel.app/badges-nuvio-official-gold.json` |
| Vishal | Vishal Custom Badges logos in outline boxes, solid resolution boxes; 36 filters, combos shown as separate badges | `https://savantguarded-nuvio-badges.vercel.app/badges-vishal.json` |

## How it works

- Images are 80 px tall PNGs in `public/img/`, served with a one-year immutable cache, so a changed image always gets a **new file name** (e.g. `tiered-v2-…` → `tiered-v3-…`).
- Nuvio draws the chip (20 dp tall, 6 dp corners, image slot 34–92 dp wide). The filled packs bake only the text into the image and set the chip fill per filter. Keep every image at or under 92 dp wide (460 px) or Nuvio shrinks it.
- Badge order in the sources list follows filter order in the JSON.

## Rebuilding the text packs

```
mkdir -p .work && cd .work
npm pack geist && mkdir g && tar -xzf geist-*.tgz -C g
npm pack @tabler/icons && mkdir tabler && tar -xzf tabler-icons-*.tgz -C tabler
cd .. && python3 -I scripts/build-tiered-pack.py && python3 -I scripts/build-filled-pack.py
```

`scripts/lib/variants.py` holds the tiered layout rules (labels, suffixes, tiers, spacing). The Nuvio Official packs are built by `scripts/build-official-pack.py <palette> <saved badge.json>` from mono plus a saved copy of the official generator's pack (link in its header) and Roboto 700 for the text badges the generator has no icon for. The old `badges-colorful.json` link redirects to the Colorful one. The logo packs (main, solid, mono) are built by the other scripts from their source repos; see each script's header.
