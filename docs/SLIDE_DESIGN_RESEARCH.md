# Slide design research — principles applied to the GCI deck

**Research date:** 17 December 2026  
**Purpose:** Refactor the Python-pptx generator into a human, modern, jury-ready executive deck without changing verified project numbers.

## Principles adopted

### 1. Design the story before decorating the slides
Duarte recommends starting from the story and the audience's needs, then turning the story into visual concepts. The deck therefore follows a clear decision journey: balanced sample caveat → observable pain points → ranked risk → economic gate → controlled pilot → Madagascar validation boundary.

### 2. Treat slides as “glance media”
Duarte's Glance Test says the audience should grasp the meaning quickly, rather than read dense bullets while listening to the presenter. The new generator uses one takeaway title per slide, short supporting copy, large numbers, and a dominant visual. Long explanations are removed from the slide surface.

### 3. One idea per slide
Each slide now has one decision-relevant message. Multi-part material is split into separate visual groups instead of being placed in a single text wall. The deck keeps the approved 15-slide sequence but reduces the number of competing elements on each page.

### 4. Use visual hierarchy deliberately
Nielsen Norman Group identifies color/contrast, scale, and grouping/proximity as the main tools for guiding the eye. The new design uses a three-level hierarchy:

- **Takeaway:** large navy action title.
- **Evidence:** one dominant figure, number, or visual mechanism.
- **Context:** small supporting copy and source footer.

No slide uses more than one dominant accent color for the main message.

### 5. Make contrast carry the narrative
Duarte describes contrast as a way to alternate “what is” and “the problem and the selected solution,” selected problem and solution, or risk and opportunity. The deck alternates light evidence slides with stronger dark or accent moments: the balanced-sample warning, the model result, the positive US model case, and the negative Madagascar transfer test.

### 6. Let content breathe
Duarte and Nielsen Norman Group both emphasize whitespace as an attention and grouping mechanism. The refactor uses wider margins, fewer cards, larger gaps between groups, and no decorative elements without a communicative purpose.

### 7. Keep typography readable at a distance
Microsoft recommends sans-serif fonts, at least 18 pt for accessible presentation text, solid backgrounds, strong contrast, and sufficient whitespace. The generator uses Aptos, a warm off-white background, dark navy text, 18–20 pt body copy where possible, and small source text only for footers.

### 8. Do not rely on color alone
Microsoft notes that color should not be the only carrier of meaning. The new deck pairs color with labels, position, shape, and explicit words such as “local inputs required,” “EV > 0,” “control,” and “break-even.”

### 9. Minimize tables
Microsoft recommends avoiding tables when a clearer visual exists. The model comparison is rendered as a compact scorecard with a highlighted champion row; the risks are rendered as short grouped statements rather than a dense table.

## Sources

- Duarte, “4 tips and 1 tool that will help you perfect your slide design,” https://www.duarte.com/blog/perfect-your-slide-design/ — storytelling, glance media, one idea per slide, simplicity, consistency, flow, contrast, whitespace.
- Duarte, “The ultimate guide to contrast: What your presentation is missing,” https://www.duarte.com/blog/ultimate-guide-to-contrast/ — narrative contrast, visual contrast, current state versus future state, problem versus solution.
- Nielsen Norman Group, “Visual Hierarchy in UX: Definition,” https://www.nngroup.com/articles/visual-hierarchy-ux-definition/ — hierarchy through color/contrast, scale, grouping, proximity, common regions, and the squint test.
- Microsoft Support, “Make your PowerPoint presentations accessible to people with disabilities,” https://support.microsoft.com/en-us/accessibility/powerpoint/make-your-powerpoint-presentations-accessible-to-people-with-disabilities — readable fonts, whitespace, contrast, meaningful titles, reading order, avoiding dense tables, alt text.
- Microsoft Support, “Video: Use more accessible colors and styles in slides,” https://support.microsoft.com/en-us/powerpoint/accessibility/video-use-more-accessible-colors-and-styles-in-slides — off-white backgrounds, sans-serif fonts 18 pt or larger, solid contrasting backgrounds, and using more than color to differentiate information.

## Non-negotiable project controls preserved

- Exactly 15 slides.
- All content remains in English, as required by the project.
- Model name, evaluation metric, and exact score remain visible on Slide 8.
- Figures are reused from `outputs/figures/` without redrawing or altering their numbers.
- Madagascar is presented with a direct negative transfer result, not an ROI-positive recommendation.
- No hidden OCR or tutorial instructions are inserted.
