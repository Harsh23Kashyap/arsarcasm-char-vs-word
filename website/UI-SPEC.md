# UI spec: ArSarcasm character n-gram study

## Audience and job
A reader in Arabic NLP (the paper's authors or a student in that area) who wants to know in one screen what ArSarcasm set out to measure, what we reran, and whether character n-grams help on its released test file. Second job: let them open a real test tweet, see why each model called it the way it did, compare the two calls and export the case.

## Research object and visual direction
The object is a single Arabic tweet as an annotator sees it: a short right-to-left line with dialect, a gold label, and two model calls. The site is built as a stack of tweet slips on warm paper. The char model's evidence is drawn as magenta marker strokes under the character n-grams it weighted; the word model's evidence is drawn as thin grey boxes around whole words. That pair of marks is the whole argument of the study: sub-word pieces against whole words.

## Type pairing
- Headings: Iowan Old Style, then Palatino and Georgia, weight 500.
- Body: system sans (system-ui, -apple-system, Segoe UI), 17px, line height 1.6.
- Tweet text: Geeza Pro, Noto Naskh Arabic, Arial; 20px, line height 1.8, letter spacing 0, `lang="ar" dir="rtl"`.
- N-grams and figures: ui-monospace, SF Mono, Menlo; tabular figures.

## Palette with contrast (palette.json holds every pair)
- Light: paper #f6f4ef, slip #ffffff, ink #1f1d1a (15.3:1 on paper), muted #57524a (7.05:1), accent #b80995 (5.44:1 on paper, 5.98:1 on slip), word box #6b665d (5.7:1 on slip).
- Dark: ground #17161b, slip #211f26, ink #ece8e1 (14.74:1), muted #aaa49b (7.28:1), accent #f08bd4 (8.01:1), word box #8f897f (4.7:1 on slip).
- The accent appears in three places only: the char marks, the char series in the chart, and the primary button.

## Spacing
4px grid. Slip padding 20, section gap 48, list row height 48, gap inside groups 8, between groups 24. Page edge 24 on small screens, 32 on wide.

## Layout archetype
First screen is a split: on the start side the question, the paper's result and our finding with its control; on the end side one saved tweet slip with both kinds of marks. Then two columns, "The paper" and "Our study", each under headings that name their own setting (the paper's BiLSTM on its test split; our two TF-IDF arms on the released test file). Then the tweet bench: case list, evidence slip, compare toggle, export. One chart. Then closed disclosures for methods, limits, evidence and sources. Everything stacks into one column under 860px and at 200% text.

## Signature visualisation
The marked tweet slip. Each char n-gram the model weighted gets a 3px magenta underline stroke on every place it occurs inside the tweet; each word-model term gets a 1px grey box. A "Show" switch toggles char marks, word marks, or both.

## Measured chart
One SVG dot chart: sarcastic precision against recall for the word arm and the char arm on the 2,110 tweet test file (C4), with a short arrow from word to char. No paper values on this chart, because they come from a different model and split.

## Control states
Buttons and list rows: rest, hover (slip tint), focus (2px accent outline, 2px offset), pressed (`aria-pressed`/`aria-current`), disabled (muted text, no pointer). All controls at least 44px tall.

## Motion
One user-started walk-through steps through the bench cases, 1.6 seconds each, finite (stops after the last case), pausable, paused on hidden tabs, skipped to the last state under reduced motion. No other animation.

## Copy tone
Plain and specific, numbers with denominators, no exclamation marks, no hype. Labels in sentence case without trailing periods. Redaction is stated next to every tweet list.

## References and the decision each informed
1. The ArSarcasm paper's Table 3 and Figure 2 (dialect by label counts): dialect is a first-class field on every slip.
2. Unslop signs (Damir Sokolovsky, CC BY 4.0): one accent used for one meaning, no uppercase tracked labels, quiet chrome.
3. Unslop RTL rules: `dir="rtl"` on tweet text only, `<bdi>` for tags, Arabic line height 1.8 and zero tracking.
4. Annotation tools such as brat and doccano: underline and box marks over the running text instead of a separate token table.
