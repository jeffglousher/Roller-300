---
type: "Component Candidate Evidence"
title: "Purchased wheel opportunity"
description: "Dated wheel and tyre alternatives, published mass and scoped native screening; no replacement selected."
tags: ["roller-300", "bom", "wheel", "candidate"]
status: "draft"
generated:
  by: "Codex/gpt-6.1-sol"
  at: "2026-10-16T04:47:37.616778+00:00"
checked_date_local: "2026-10-15"
selected_product: null
received_measurements: null
physical_fit_results: null
sources:
  - id: "ampflow"
    resource: "https://www.ampflow.com/electric-wheel-motors/"
    checked_date_local: "2026-10-15"
    basis: "Primary wheel and retention description."
  - id: "battlekits"
    resource: "https://battlekits.com/wheels/"
    checked_date_local: "2026-10-15"
    basis: "Primary 10W product weight, dimensions and price. Same Powerhouse Engineering entity as AmpFlow; contact-page identity sources are in the study."
  - id: "drawing"
    resource: "https://battlekits.com/wheels/drawings/10W.gif"
    checked_date_local: "2026-10-15"
    basis: "Primary orthographic drawing, visually inspected; complete axial hub section absent. Archived with SHA256 in the study."
  - id: "photo"
    resource: "https://battlekits.com/wheels/pictures/10W.jpg"
    checked_date_local: "2026-10-15"
    basis: "Primary product photo, visually inspected; insert removability cannot be established from it."
  - id: "oregon"
    resource: "https://www.oregonproducts.com/en/wheel%2C-semi-pneumatic%2C-ribbed-tread/p/72-110"
    checked_date_local: "2026-10-15"
    basis: "Primary manufacturer dimensions; tread-description inconsistency retained."
  - id: "greentyre"
    resource: "https://www.greentyre.co.uk/wheelchair-tyres.php"
    checked_date_local: "2026-10-15"
    basis: "Primary Spinner Spin-10 tyre-only dimensions and mass; complete rim-seat section absent."
  - id: "study"
    resource: "../../design/purchased-wheel-candidates.json"
    checked_date_local: "2026-10-15"
    basis: "Current source register, archived drawing/photo, retained S31 baseline and engineering inferences."
---

The current design uses a 230 mm printed rigid rim and a provisional 246 mm finished tread envelope. The tread attachment is unfinished. The selected 336.71 g / 8 h 38 min print estimate includes supports; it is not the mass of a complete rim, tread and mounting assembly. Compare complete assemblies before choosing a purchased wheel.[^study]

AmpFlow/BattleKits 10W is listed at 254 mm diameter, 38.1 mm tyre width, 2.4 lb (about 1,089 g) each and $69 each. The pair is about 2.18 kg before a new adapter. This is manufacturer catalogue weight, not a received measurement; component mass breakdown is absent. The published mass makes it a conditional candidate rather than an automatic improvement.[^battlekits]

The drawing calls out a 0.751 inch bore (19.0754 mm nominal) and 0.251 inch keyway (6.3754 mm nominal). Its title block literally prints `.XXX +.001`, with no minus bound, whereas the two-decimal line explicitly prints `.XX +/-.020`. Do not silently convert the first line into a symmetric fit tolerance. The 1.50 inch body-width dimension excludes visibly projecting central hub ends; complete hub, discs, spacer and adapter width remains unknown.[^drawing]

The photo shows a moulded ribbed wheel, metal centre insert, separate key and two retaining discs. It does not establish that the insert can be removed without damage. The existing four 4.4 mm holes on a 16 mm square overlap the drawing's nominal bore in a common plane by about 0.424 mm radially. Directly drilling the present hole pattern into this wheel is therefore not an accepted attachment. Preserve the metal hub and independently supported uncut D8 shafts while evaluating a separate positive-drive interface.[^photo][^study]

Oregon72-110 remains a lower-cost complete-wheel lead, nominally 254 x 44.45 mm with an offset hub. Its net mass, exact web section and positive drive conversion are unresolved; the published packaged weight is not adopted as net wheel weight. Its catalog's ribbed/diamond descriptions conflict.[^oregon]

Greentyre Spinner Spin-10 is a tyre-only alternative listed at 250 x 50 mm and 780 g. The published `Int rim size 30-32` entry does not define a complete seat diameter or bead profile. Obtain the full seat, tolerances and torque-retention details before designing a matching rim; approximate outside diameter does not prove a fit on our 230 mm rim. The 50 mm width requires checking the complete installed envelope.[^greentyre]

The native study uses a filled annulus over only the dimensioned 10W body band, with the drawing's two-decimal maximum diameter/width and the full assumed axial endplay. Undimensioned hub projections, retention hardware and a new adapter are absent. The study is separate from qualification of the complete vendor wheel, real running clearance, tool access and physical fit. Both uncut shafts still require a conservative 302.4 mm envelope before any new projections. The [source-bound native review](../../design/purchased-wheel-envelope-review.json) contains 396 exact pair checks across both sides and centres Y+/-130,132,134 mm. Every filled gauge overlaps its current metal wheel hub; excluding only that hub leaves nominal minimum separations of 0.996, 2.996 and 4.822 mm respectively. Filled recesses make the hub overlap inconclusive for the real wheel. Prefer Y+/-132 mm for the next interface study: about 3 mm nominal body-band/retainer separation with a 303.008 mm mirrored band span before unknown projections. This is a study position, not an accepted mounting arrangement. Full attachment and hub section are the next decision inputs; current saved CAD, BOM selection and staged print project remain the baseline.[^study]

[^ampflow]: Manufacturer page checked 2026-10-15: https://www.ampflow.com/electric-wheel-motors/
[^battlekits]: Manufacturer product table checked 2026-10-15: https://battlekits.com/wheels/
[^drawing]: [Archived primary drawing](../../design/vendor/purchased-wheel/ampflow-10w-drawing.gif), checked 2026-10-15: https://battlekits.com/wheels/drawings/10W.gif
[^photo]: [Archived primary photo](../../design/vendor/purchased-wheel/ampflow-10w-product.jpg), checked 2026-10-15: https://battlekits.com/wheels/pictures/10W.jpg
[^oregon]: Manufacturer page checked 2026-10-15: https://www.oregonproducts.com/en/wheel%2C-semi-pneumatic%2C-ribbed-tread/p/72-110
[^greentyre]: Manufacturer table checked 2026-10-15: https://www.greentyre.co.uk/wheelchair-tyres.php
[^study]: [Dated candidate and source register](../../design/purchased-wheel-candidates.json); [current authored dimensions](../../parameters.json); [retained native bounds](../../design/battery-corridor-review.json).
