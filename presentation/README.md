# PFE HTML presentation — neurodynamic mobilisation in cervicalgia

An interactive, browser-based defence deck for the PFE of **Tayssir Ghidhaoui** (third-year physiotherapy, UPSAT Sousse).

**Status:** draft protocol presentation. Every unconfirmed value is visibly marked as a placeholder. No results, patient data, sample size, ethics approval or recruitment dates have been invented.

---

## Open the presentation

### Option 1 — double-click (simplest)

Open `presentation/index.html` in Chrome, Edge or Firefox.

### Option 2 — local server (recommended for presenting)

From the repository root:

```powershell
python -m http.server 8080
```

Then open <http://localhost:8080/presentation/index.html>.

A local server is not required for the deck to work; it avoids browser restrictions in some managed environments and gives cleaner full-screen behaviour.

---

## Navigation

| Action | Control |
|---|---|
| Next / previous slide | `→` `←`, `↓` `↑`, `Space`, `Page Up` / `Page Down` |
| First / last slide | `Home` / `End` |
| Slide overview | `O`, or the **Overview** button (top right) |
| Speaker notes drawer | `N`, or the **Notes** button (top right) |
| Fullscreen | `F`, or the expand button (top right) |
| Print / export PDF | `P`, or `Ctrl+P` |
| Close an overlay | `Esc` |
| Touch | swipe left / right |

The bottom control bar shows the section and the slide counter. The thin bar at the top is the progress indicator.

Speaker notes are embedded in the HTML and are also available as a standalone script in `speaker-notes.md`.

---

## Export to PDF

1. Press `P` (or `Ctrl+P`).
2. Choose **Save as PDF**.
3. Set **Layout: Landscape**, **Margins: None**, **Scale: 100 %**.
4. Enable **Background graphics** so the colours and diagrams print correctly.

The print stylesheet uses a 1280 × 720 px page (16:9) and forces one slide per page. Slides 19–20 are appendices and can be excluded by changing the page range if the defence has a strict slide limit.

If a printer driver insists on A4, choose **Fit to page**; the deck will remain landscape but may add small white margins.

---

## Editing the content

| What | Where |
|---|---|
| Slide text, order, notes | `index.html` |
| Colours, typography, layout, print rules | `styles.css` |
| Navigation, overview, checklist persistence | `script.js` |
| Diagrams | `assets/*.svg` |
| Speaker script | `speaker-notes.md` |
| Information checklist | `INFORMATION_TO_COLLECT.md` |

### Replacing a placeholder

Placeholders use this markup:

```html
<span class="ph">Sample size — to calculate</span>
```

Replace the whole element with the confirmed text, or keep the element and change its label while the value is still provisional. Do **not** simply delete the placeholder without adding the approved value: an empty gap is harder to detect than a visible marker.

Placeholders appear on the title, population, design, sample size, both protocols, outcomes, statistics, ethics, timeline and appendix slides.

---

## What is confirmed and what is not

**Preserved project decisions**

- Two parallel groups.
- Ten sessions.
- NDI as the primary outcome.
- Three-month follow-up.
- Sliders first; tensioners only when predefined clinical criteria are met.
- Same conventional physiotherapy in both arms.

**Deliberately left open**

- Final title and academic details.
- Exact population definition, age range and duration threshold.
- Sample size and allocation method.
- Study site and recruitment dates.
- Conventional protocol dosage and home programme.
- Neurodynamic pathway, dosage, progression and stop criteria.
- Ethics approval and consent process.
- All results.

**Two discrepancies to resolve with the supervisors**

1. The completed supervision form lists **radicular pain (VAS/NRS)** as the primary outcome, while the current project decision used here is **NDI**. Slide 16 states this explicitly. The protocol, sample-size calculation and analysis plan must follow whichever decision is formally approved.
2. Early drafts mention a pragmatic sample of about 40–50 participants. That is **not** an approved sample size and is not shown as one. Slide 12 keeps the value blank.

The supervisor spelling is taken from the signed supervision form (**Emna Toulgui**); the planning document uses “Touilgui”. Verify the official spelling before printing.

---

## Design and accessibility

- 16:9 canvas with proportional scaling for laptop and projector.
- Restrained clinical palette: navy, teal, warm off-white, muted coral.
- No remote fonts or images; the deck works offline.
- Original SVG diagrams only; no copyrighted clinical photographs.
- Keyboard focus states, ARIA labels, live slide counter and reduced-motion support.
- Placeholders are visually distinct and labelled, not blank spaces.
- Text contrast targets WCAG AA for body text.

The deck is a static site: no build step, no dependencies, no network access.

---

## Files

```text
presentation/
├── index.html                 20 slides, embedded speaker notes
├── styles.css                 screen, print and responsive styles
├── script.js                  navigation, overview, notes, checklist storage
├── speaker-notes.md           full oral script with timings
├── INFORMATION_TO_COLLECT.md  detailed checklist for supervisors and placement
├── README.md                  this file
└── assets/
    ├── nerve-pathway.svg      original educational schematic
    ├── nerve-mark.svg         original decorative motif
    ├── favicon.svg            deck icon
    └── README.md              asset provenance and licence notes
```

---

## Verification performed

- All 20 slides rendered in Chromium at 1280 × 720 and at scaled laptop sizes.
- Keyboard, button, overview, notes drawer, fullscreen and hash navigation tested.
- Print preview checked in landscape 16:9; one slide per page.
- No horizontal or vertical overflow in the slide canvas.
- No broken image paths; all assets are local.
- No invented results, participant numbers, p-values, approval numbers or dates.
- The three clinical labels are explicitly distinguished; a positive ULNT is not presented as a diagnosis of radiculopathy.
- Tensioner progression is criteria-based, not scheduled.
- The deck is not called an RCT; the label is conditional on approved randomisation.

Last content review: 1 December 2026.
