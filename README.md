# Sanzo Wada Color Palettes

An AI agent skill that grounds web, app, and UI design in all **348 curated color combinations** from Sanzo Wada's *A Dictionary of Color Combinations* (1933–34), complete with mood tags, light/dark theme roles, and precomputed WCAG contrast ratios.

**The problem:** Left to themselves, coding agents default to the same generic Tailwind blue/purple gradients, invent arbitrary hex codes, and ship unreadable contrast.

**The fix:** Give the agent a deterministic palette search tool and four strict color rules.

![Before and after using Sanzo Wada Color Palettes](assets/before-after.png)

---

## The Four Principles

1. **Search Before Guessing**
   Never load the full JSON or invent hex codes from memory. Query `scripts/find_palette.py` by mood, domain (`--use`), temperature, tone, size, or accessibility.
2. **Verify Contrast First**
   Body text must meet WCAG `AA` (`>= 4.5:1`). If a historical print combination fails direct text contrast, keep the Wada hues for accents/surfaces and pair them with a subtly tinted neutral ink/canvas.
3. **Enforce 60 / 30 / 10**
   Assign clear visual hierarchy: `60%` background canvas, `30%` secondary surfaces/cards/borders, `10%` accent/CTAs.
4. **Stay Faithful to the Palette**
   Emit semantic CSS custom properties (`--color-bg`, `--color-text`, `--color-accent`, etc.) using the exact palette hex values—derive hover/muted states via opacity or `color-mix()`, never by adding unrelated hues.

---

## Install

Requires **Python 3** (standard library only, no pip packages).

**Claude Code (personal skill):**
```bash
git clone https://github.com/Rayed-Hasan/sanzo-wada-skills.git ~/.claude/skills/sanzo-wada-palettes
```

**Cursor / Codex (personal skill):**
```bash
git clone https://github.com/Rayed-Hasan/sanzo-wada-skills.git ~/.cursor/skills/sanzo-wada-palettes
```

**Project-local or any other agent:**
Copy this folder into your project's skills directory (or point your agent at `SKILL.md`).

> **Note:** For `claude.ai` (Settings > Capabilities > Skills), zip this folder so `SKILL.md` sits at the root of the zipped folder.

---

## Usage

Once installed, just ask naturally:

- *"Design a landing page for a calm meditation app."*
- *"Pick an accessible dark-mode palette for a fintech dashboard."*
- *"Fix the colors and contrast on my portfolio."*

### What the agent sees

```text
$ python scripts/find_palette.py --mood calm --accessible --limit 2
9 match(es)

#119  cool/mid/moderate  moods: calm, professional, trustworthy
  colors: Light Glaucous Blue #a5c8d1 | Dark Tyrian Blue #12354e
  light theme -> bg #a5c8d1  text #12354e (7.16:1 AAA)  accent -  secondary None
  for: fintech, SaaS, healthcare, B2B dashboards; corporate sites, consulting, documentation; wellness, meditation, mental-health, reading apps

#139  cool/mid/moderate  moods: calm, professional, trustworthy
  colors: Salvia Blue #97acc8 | Deep Indigo #051230 | Neutral Gray #b6bfc1
  light theme -> bg #b6bfc1  text #051230 (9.87:1 AAA)  accent #97acc8 (1.24:1 fail)  secondary None
  for: fintech, SaaS, healthcare, B2B dashboards; corporate sites, consulting, documentation; wellness, meditation, mental-health, reading apps
```

---

## What's Inside

| Path | Purpose |
|---|---|
| `SKILL.md` | Agent instructions, 60/30/10 hierarchy, WCAG fallback rules, CLI reference |
| `references/palettes.json` | All 348 Wada palettes with hex codes, mood tags, theme roles, and WCAG contrast |
| `scripts/find_palette.py` | Zero-dependency CLI to filter palettes by mood, use, tone, and contrast |
| `scripts/build_palettes.py` | Regenerates `references/palettes.json` from `scripts/raw.txt` |
| `scripts/raw.txt` | Raw 348 palette definitions |

---

## Credits

Colors by Sanzo Wada (*A Dictionary of Color Combinations*, 1933–34); hex data via https://colors.elwyn.co. See [ATTRIBUTION.md](ATTRIBUTION.md). Code: [MIT](LICENSE).
