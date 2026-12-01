# Taste
- Interface texts (labels, captions, help) should be simple, clear, and free of technical jargon — written so any employee can understand them, in anticipation of staff rotation. Confidence: 0.9
- Optional form fields must not block submission: leaving them empty should be accepted silently (no validation error) rather than forcing the user to fill them in. Confidence: 0.6
- For visual/UI work, wants the actual rendered screen inspected (screenshot + vision review) rather than trusting code-level checks alone. Confidence: 0.6
- UI must be readable in dark mode: text/labels rendered on dark backgrounds should be light (white), i.e. colors adapt to the active theme instead of hardcoded dark defaults. Confidence: 0.7
- Chart value axes must always start at 0; never allow auto-scaled negative axis minimums (e.g. force `domainMin=0` instead of relying on default bar chart scaling). Confidence: 0.85
- Aggregated/grouped data in charts (e.g. a top-N "Otros" bucket) must be transparent: name the group descriptively, state the grouping rule in a caption, and expose exactly which items/counts it contains. Ambiguous axis labels without context are treated as a defect. Confidence: 0.65
