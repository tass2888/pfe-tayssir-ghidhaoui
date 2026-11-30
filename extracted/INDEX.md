# Index — text extraction and OCR of re.zip

| Document | Pages | Native chars | Images | Figure OCR regions | Image OCR blocks |
|---|---|---|---|---|---|
| 682edf6ee4b2d_IJAR-50874 | 11 | 35,198 | 9 | 6 | 7 |
| Effectiveness-of-neural-mobilisation-for-the-treatment-of-nerve-related-cervicobrachial-pain | 13 | 72,017 | 8 | 8 | 8 |
| journal.pone. | 13 | 44,568 | 2 | 1 | 1 |
| journal.pone.0278177 | 13 | 44,582 | 2 | 1 | 1 |
| kim2017 | 9 | 36,419 | 5 | 5 | 5 |
| shacklock2012 | 6 | 20,767 | 20 | 20 | 20 |

## Files
- `text/<doc>.txt` — native text per page (page markers `===== PAGE n/N =====`)
- `<doc>.md` — full text + figure OCR + image OCR, single file
- `ALL_TEXT.md` — every document in one file
- `images/<doc>/` — images embedded in each PDF (jpg/png)
- `ocr_figures/<doc>/pNN_figN.txt` — OCR of each figure region rendered at 300 dpi (+`_FIGURE_OCR.txt` combined)
- `ocr/<doc>/` — OCR of each raw embedded image (+`<doc>_OCR.txt` combined)

Notes:
- `journal.pone..pdf` and `journal.pone.0278177.pdf` are the same PLOS ONE article (identical text and images).
- OCR engine: RapidOCR (PP-OCR models, CPU). Chart/table figures are plain photos of graphics, so OCR returns labels and numbers without the table/chart structure; the original images are kept for reference.
- Text in `shacklock2012` is French; a few accented characters in the original PDF's font map are correct in the extracted text (é, è, à…), some typographic quotes may render as `?` in terminals that are not UTF-8.