# Unslop review

Method: the signs list from Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), read against three QA screenshots: desktop-home, tablet-text-200 and phone-text-250.

## Direction
- Product: a rerun of the ArSarcasm sarcasm study with a bench of real test tweets.
- Character: exact, quiet, a little warm.
- World: an annotator's desk, paper slips and a marker pen.
- Moment: the tweet slip with magenta strokes under char n-grams and grey boxes around words.
- Signature: the two kinds of marks, used on the lead slip, the bench slip and the evidence terms.

## Signs found and fixed
- Body text was set in px while headings used rem, so at 200% and 250% text the headings grew and the body stayed small. Body and reserved heights now use rem.
- The lead slip and the bench slip reserved more height than a short tweet needs, leaving an empty band above the caption on desktop. Reserved height cut to 9rem.
- Definition values were indented by the browser's default dd margin, so figures did not line up with their labels. Margin removed.
- The rotated y-axis label read as text squeezed into a narrow column at enlarged text; it is now a horizontal "Precision" label at the top of the axis.

## Signs checked and absent
No gradients, glows, glass cards, emoji in the interface (emoji appear only inside quoted tweets), uppercase tracked labels, pill badges, hype copy, exclamation marks or rainbow chart colors. One accent, used for the char marks, the char series and the two primary buttons. Arabic text has zero letter spacing, line height 1.8 and `dir="rtl"` on the tweet only.

## QA
Final run: QA PASS, 38 of 38 checks. Earlier failing reports are in qa/history/.
