# news-image-20261204-hermes

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/mannamemmna/news-image-20261204-hermes/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/mannamemmna/news-image-20261204-hermes/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

One 1024x1024 newspaper front page for **Friday 4 December 2026**: Nvidia's chief
conceding under Senate questioning that chips are smuggled, India's Parliament
clearing a 33 per cent women's quota, a missile through a Kyiv shopping mall,
and six more stories of the day. Drawn by a deterministic Pillow program — same
bytes on every run, no network, no clock, no RNG.

## What is on the page

- **Masthead** — THE DAILY LEDGER, WORLD EDITION, over a crimson date band that
  states the day: FRIDAY 4 DECEMBER 2026.
- **Hero** — a drawing of three pinned accelerator packages on a dark board
  behind the day's largest type: NVIDIA CEO ADMITS / CHIPS SMUGGLED, with a deck
  on the three-hour bipartisan hearing and Trump's "Babe Ruth" post, and the
  source line (CNN, AP, AFP).
- **Two feature cards** — SOUTH ASIA (the 132nd Amendment clears the Rajya Sabha
  177-65, 33 per cent women's quota, an 850-seat Lok Sabha) and EUROPE (a missile
  through an Obolon mall kills four in Kyiv, the German embassy hit).
- **Also on the day** — six one-line briefs: Geneva (record El Niño, November
  above 2°C), Gaza (storm floods 2,800 shelters), Caracas ($21.95bn quake
  recovery), Singapore (a broker breach at 85,000 clients), Warsaw (a 14-year-old
  held over a bomb plot), New York ($31bn tariff-refund suit).
- **Colophon** — the outlets each item was checked against.

Every headline was cross-checked in at least two independent outlets (Reuters,
AP, AFP, CNN, The Hindu, Le Monde, Euronews, Business Times) for the right
calendar day; `notes.md` lists each item with its outlets.

## Run

```bash
mkdir -p out
MAKEFUN_OUTPUT_DIR=out node main.ts
```

`main.ts` validates the PNG (8-byte signature, IHDR first chunk, <= 1048576
bytes, each side <= 1024 px), copies it to `$MAKEFUN_OUTPUT_DIR/entry.png`
(default `/output`), then re-reads the copy to prove it landed byte-identical.
A failed gate exits 1 with one clear `ENTRY_REFUSED:` line.

## Regenerate the image

```bash
python3 generator.py      # writes entry.png (1024x1024)
```

The generator refuses to write anything if a text box would leave its panel or
overlap another string, so the layout cannot silently clip.

## License

MIT — see [LICENSE](LICENSE).
