---
name: card-news-figma
description: Create a 4-page Korean Instagram carousel (1080×1350) directly inside a Figma file using the Figma Plugin API — generates real, editable vector frames with text, shapes, and decorative elements in the "Soft Geometry" pink minimalist style (Gaegu handwritten headlines + Gowun Dodum body, soft pink palette). Use this skill whenever the user asks to make a 카드뉴스, 인스타 캐러셀, Instagram carousel, 4-page slide post, or 트렌드 카드뉴스 AND wants the result to live in Figma (not just exported files). Trigger this even when the user says casual things like "피그마에 카드뉴스 만들어줘", "Figma에 캐러셀 넣어줘", "피그마로 바로 그려줘" — the key signal is Figma + carousel together. For PDF/PNG/SVG file exports without Figma integration, use the `card-news-creator` skill instead.
---

# Card News Figma — Soft Geometry direct-to-Figma builder

This skill creates 4-page Korean Instagram carousels (1080×1350) directly inside a Figma file using the Figma Plugin API. Every element is a real, editable Figma node — not a flattened image, not an SVG import. Text is editable, shapes are vector, colors can be restyled.

The output is the "Soft Geometry" visual system: soft pink palette, Gaegu handwritten headlines paired with Gowun Dodum body text, generous whitespace, decorative pink circles in the corners. Designed for Korean trend / lifestyle / beauty / brand content.

## When to use this skill

Trigger on:
- "피그마에 카드뉴스 만들어줘" / "피그마로 캐러셀 그려줘"
- "Figma에 4페이지 카드 넣어줘"
- Any request combining Korean carousel/카드뉴스 + Figma as the destination

Do NOT use this skill for:
- File-only exports (no Figma) — use `card-news-creator` instead
- Non-Korean carousels (typography is Korean-specific)
- More or fewer than 4 pages

## Requirements

The Figma MCP connector must be available with these tools:
- `Figma:whoami` — to get the user's plan key
- `Figma:create_new_file` — to make a new Figma file (or skip if user provides existing file URL)
- `Figma:use_figma` — to execute Plugin API code in the file
- `Figma:get_design_context` — to verify the result visually

**Watch out**: Figma's Starter plan has a strict MCP tool call limit (around 5–10 calls per session). Each page roughly takes 1 use_figma call. If the limit is hit mid-build, complete remaining pages by handing the user the SVG files from the `card-news-creator` skill to drag into the same file.

## Workflow

### Step 1 — Confirm intent and gather content

Ask the user (or propose if you have enough context) for:
- **Topic** (e.g. "필코노미", "2026 뷰티 트렌드")
- **Target Figma file**: new file OR existing file URL? Default to new file.
- **Brand handle** for the footer (e.g. "@ladolf_official"). Default to "@your_brand".
- **Source line** for the cover (e.g. "트렌드코리아 2026"). Optional.

If only a topic is given, draft all 4 pages of content first (cover hook, definition, 5 patterns, CTA) and confirm before touching Figma. Each Figma call is expensive — don't burn calls on iterations the user hasn't approved.

### Step 2 — Prepare content as structured data

Build a JavaScript object in your head (or scratchpad) with this exact shape. **Read `references/content_schema.md` for the full field reference and inline markup rules.**

```javascript
const content = {
  meta: {
    category: "소비 & 라이프스타일",
    tag: "2026 TREND",
    brand: "@your_brand",
    source: "트렌드코리아 2026 선정 핵심 키워드"
  },
  page1: { headline: [...], subcopy: [...], keyword: "..." },
  page2: { index_label: "...", headline: [...], before: [...], after: [...], highlight: "..." },
  page3: { index_label: "...", headline: [...], items: [{title, desc}, ... 5 items] },
  page4: { index_label: "...", headline: [...], invitation: [...], ctas: [...3 strings] }
};
```

Lines with color accents use a runtime split — there's no `#...#` markup here. The build code handles accent words by creating separate text nodes per color segment. See `references/build_patterns.md`.

### Step 3 — Create or reuse a Figma file

```
1. Call Figma:whoami to get planKey
2. If user wants new file:
     Call Figma:create_new_file with editorType="design",
     fileName="<topic> 카드뉴스", planKey=<key from whoami>
     Capture the returned file_key
3. If user provided existing file URL:
     Extract file_key from URL like
     https://www.figma.com/design/{file_key}/...
```

### Step 4 — Build each page via Figma:use_figma

**Build one page per `use_figma` call.** Do not attempt to build all 4 pages in a single call — the code length and the risk of partial failure both grow too quickly.

Page positions in the file (x coordinate, all at y=0):
- Page 1: x=0
- Page 2: x=1180
- Page 3: x=2360
- Page 4: x=3540

This gives 100px gutters between 1080-wide frames.

For each page, follow the patterns in `references/build_patterns.md`. The key recipe is:
1. Declare `C` (colors), `solidFill()`, `makeText()`, `makeRect()`, `makeCircle()` helpers at the top
2. Load fonts: `await figma.loadFontAsync({family: 'Gaegu', style: 'Bold'})` and `'Gowun Dodum' Regular`
3. Create the 1080×1350 frame with BG fill
4. Append decorative circles, header pill, headline text nodes, content nodes, page number
5. Return the frame ID with `return f.id;` so you can verify it

### Step 5 — Verify with Figma:get_design_context

After each page (or at minimum after the last page), call `get_design_context` with the frame ID to fetch a screenshot. Inspect it for:
- Text overlap or runoff past the right edge
- Missing accent colors
- Wrong vertical positions (text cut off at top or bottom)

If something is broken, fix via another `use_figma` call to that specific node.

### Step 6 — Share the file URL

Always end by giving the user `https://www.figma.com/design/{file_key}` and a 1-line description of what's in the file.

## Reference files

- `references/build_patterns.md` — Helper functions, font loading, accent splitting, full page recipes
- `references/content_schema.md` — Content data structure with examples
- `references/design_system.md` — Color, typography, spacing tokens

## Failure modes and recovery

**MCP rate limit hit mid-build (Starter plan)**:
- Don't retry — it won't reset for a while.
- Tell the user: "Pages X and Y are done; the Starter plan limit blocks more API calls right now."
- Hand them the SVG export approach from `card-news-creator` skill so they can drag in the remaining pages.
- Both skills use the same design system, so the result looks identical.

**Font not found**:
- Wrap `loadFontAsync` in a try/cascade as shown in `references/build_patterns.md`.
- Korean fonts on Figma's servers usually include Gaegu and Gowun Dodum. If not, fall back to Nanum Pen Script (handwritten) + Noto Sans KR (body).

**Text node positioning wrong**:
- Figma text positions text.y at the top of the bounding box, NOT the baseline like SVG.
- For a baseline-anchored layout from SVG coordinates, subtract approximately `fontSize * 0.85` from the y value.
- The build_patterns reference has tuned y offsets for each font size — use those.

**Frame appears empty in screenshot**:
- Children weren't appended to the frame. Every `figma.create*()` call returns a node that lives on the current page by default — you MUST `frame.appendChild(node)` to nest it.
- Check `frame.children.length` after building.
