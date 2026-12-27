# Pistachio print menu — source

Two-page A4 menu (front/back), royal blue, printed from Chrome headless.

## Files
- `menu_data.py` — the ONLY file to edit for items/prices. Sections:
  `{"t": title, "cols": [...], "items": [[name, price], ...]}`
  price is an int, or `[quarter, half, kilo]` for 3-size sections (the builder
  prints them right-to-left under ك / نص / ربع, so kilo lands under ك).
  Item names are already FULL names ("بسبوسة سادة", not "سادة").
- `build.py` — renders `menu.html` and `Pistachio-Menu-A4.pdf`.
- `assets/logo_disc.png` — Zizo's master logo, circular crop, transparent.
- `assets/qr_card.png` — the menu QR card in the footer.
- `Pistachio-Menu-A4-v4.pdf` — current approved-for-review output (27 Dec 2026, v4: مافلين removed, one branch + one phone).
- `reference-approved-596d8120.pdf` — the approved design this one is built from.
- `_menu_data-before-27dec.py` — the data as it was before Zizo's 27 Dec edits.

## Build
Needs `google-chrome`, python3, and Noto Sans Arabic + Noto Kufi Arabic fonts
(`/usr/share/fonts/truetype/noto/`).

    python3 build.py

Writes `menu.html` + `Pistachio-Menu-A4.pdf` next to build.py. It measures every
card in headless Chrome, shrinks a card's font until no name and no price pill
overflows, then balances the 4 columns and stretches the gaps to fill the page.

Page 1 has the logo header (35 mm); page 2 has no title on purpose (Zizo asked
for the wordmark removed so the space goes to the cards).

## Notes
- Two pages, 4 columns each. Page 1: 18 sections / 128 items. Page 2: 23 / 137.
- Fonts: Noto Kufi Arabic Bold for section headers, Noto Sans Arabic SemiBold
  for names, Noto Sans Arabic Bold for prices.
