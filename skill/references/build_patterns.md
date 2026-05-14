# Build patterns — Figma Plugin API recipes

This file is the technical playbook for building Soft Geometry carousel pages with the Figma Plugin API. Copy these patterns directly into your `Figma:use_figma` calls.

## Standard boilerplate for every page

Every `use_figma` call should start with this exact block. Each call is independent — re-declare everything.

```javascript
// ===== Design tokens =====
const C = {
  BG:          { r: 0.992, g: 0.957, b: 0.969 }, // #FDF4F7
  PINK_50:     { r: 0.984, g: 0.918, b: 0.941 }, // #FBEAF0
  PINK_100:    { r: 0.957, g: 0.753, b: 0.820 }, // #F4C0D1
  PINK_200:    { r: 0.929, g: 0.576, b: 0.694 }, // #ED93B1
  PINK_ACCENT: { r: 0.831, g: 0.325, b: 0.494 }, // #D4537E
  PINK_800:    { r: 0.600, g: 0.208, b: 0.337 }, // #993556
  INK:         { r: 0.294, g: 0.082, b: 0.157 }, // #4B1528
  WHITE:       { r: 1, g: 1, b: 1 },
};
const solidFill = (c, opacity = 1) => [{ type: 'SOLID', color: c, opacity }];

// ===== Font loading =====
const gaeguFont = { family: 'Gaegu', style: 'Bold' };
const gowunFont = { family: 'Gowun Dodum', style: 'Regular' };
await figma.loadFontAsync(gaeguFont);
await figma.loadFontAsync(gowunFont);

// ===== Helpers =====
const makeText = (chars, x, y, fontSize, font, color, opts = {}) => {
  const t = figma.createText();
  t.fontName = font;
  t.fontSize = fontSize;
  t.characters = chars;
  t.x = x; t.y = y;
  t.fills = solidFill(color);
  if (opts.textAlignHorizontal) t.textAlignHorizontal = opts.textAlignHorizontal;
  if (opts.letterSpacing) t.letterSpacing = { value: opts.letterSpacing, unit: 'PIXELS' };
  return t;
};
const makeRect = (x, y, w, h, fill, opts = {}) => {
  const r = figma.createRectangle();
  r.x = x; r.y = y; r.resize(w, h);
  r.fills = fill ? solidFill(fill, opts.opacity ?? 1) : [];
  if (opts.cornerRadius !== undefined) r.cornerRadius = opts.cornerRadius;
  if (opts.stroke) {
    r.strokes = solidFill(opts.stroke);
    r.strokeWeight = opts.strokeWeight ?? 1;
  }
  return r;
};
const makeCircle = (cx, cy, radius, fill, opts = {}) => {
  const e = figma.createEllipse();
  e.x = cx - radius; e.y = cy - radius;
  e.resize(radius * 2, radius * 2);
  e.fills = solidFill(fill, opts.opacity ?? 1);
  return e;
};
```

## Font fallback (only needed if Gaegu/Gowun Dodum fail to load)

Figma's server-side font library usually has both. But if loading throws, cascade through alternates:

```javascript
const tryFonts = async (candidates) => {
  for (const f of candidates) {
    try { await figma.loadFontAsync(f); return f; } catch (e) {}
  }
  const fallback = { family: 'Inter', style: 'Regular' };
  await figma.loadFontAsync(fallback);
  return fallback;
};
const gaeguFont = await tryFonts([
  { family: 'Gaegu', style: 'Bold' },
  { family: 'Gaegu', style: 'Regular' },
  { family: 'Nanum Pen Script', style: 'Regular' },
]);
const gowunFont = await tryFonts([
  { family: 'Gowun Dodum', style: 'Regular' },
  { family: 'Noto Sans KR', style: 'Regular' },
  { family: 'Apple SD Gothic Neo', style: 'Regular' },
]);
```

## Accent-word splitting

Figma text nodes have ONE fill color per node. To render mixed-color headlines like "사실 **'기분'** 때문" with the middle word in pink, split it into three text nodes and chain their x positions using `.width`:

```javascript
// Line: "사실 '기분' 때문"  — accent word in middle
const a = makeText('사실', 90, 538, 115, gaeguFont, C.INK);
frame.appendChild(a);
const a_w = a.width;
// 10px gap before accent
const b = makeText("'기분'", 90 + a_w + 10, 538, 115, gaeguFont, C.PINK_ACCENT);
frame.appendChild(b);
const b_w = b.width;
// 10px gap after accent
const c = makeText('때문', 90 + a_w + 10 + b_w + 10, 538, 115, gaeguFont, C.INK);
frame.appendChild(c);
```

Critical: **append each node to the frame BEFORE reading its `.width`**, or the width returns 0. Append, measure, position next.

For the body-text inline accent (no extra dx gap, natural spacing), still split into nodes but skip the +10:

```javascript
// "'필요' 또는 '욕망'에서 시작됐어요." with first phrase accented
const a = makeText("'필요' 또는 '욕망'", 90, 884, 34, gowunFont, C.PINK_800);
frame.appendChild(a);
const b = makeText('에서 시작됐어요.', 90 + a.width, 884, 34, gowunFont, C.INK);
frame.appendChild(b);
```

## Coordinate system gotchas

- Figma uses top-left origin like SVG — `x: 90, y: 500` means 90px from left, 500px from top of the FRAME (not the canvas), because the frame `clipsContent` and elements are positioned relative to it. (But note: nodes you `appendChild` to a frame still take coordinates in the FRAME's local space, NOT page space.)
- Text node `y` is the TOP of the bounding box. SVG's `y` was the baseline. For 115px Gaegu, the bounding box adds roughly `fontSize × 0.85` of vertical room above the visual baseline. The y values in `page_recipes` below are already calibrated for Figma — don't reuse the SVG y values directly.
- Centered text in a fixed-width container: create the text, then `text.resize(containerWidth, textHeight)` and `text.textAlignHorizontal = 'CENTER'`. Position text.x at the LEFT edge of where you want the center to be.

## Page positioning in the file

Put all 4 frames on the same Figma page, laid out left-to-right:

| Page | frame.x | frame.y | size |
|---|---|---|---|
| 1 — Cover | 0 | 0 | 1080×1350 |
| 2 — Definition | 1180 | 0 | 1080×1350 |
| 3 — Five Patterns | 2360 | 0 | 1080×1350 |
| 4 — CTA | 3540 | 0 | 1080×1350 |

100px gutter between frames matches the visual rhythm.

## Page 1 recipe (Cover)

```javascript
const f = figma.createFrame();
f.name = 'Page 01 — Cover';
f.resize(1080, 1350);
f.x = 0; f.y = 0;
f.fills = solidFill(C.BG);
f.clipsContent = true;

// Decorative circles
f.appendChild(makeCircle(940, 180, 120, C.PINK_100, { opacity: 0.55 }));
f.appendChild(makeCircle(130, 1180, 160, C.PINK_100, { opacity: 0.4 }));
f.appendChild(makeCircle(900, 1240, 60, C.PINK_200, { opacity: 0.5 }));

// Tag pill
f.appendChild(makeRect(90, 140, 220, 56, C.PINK_200, { cornerRadius: 28 }));
const tagText = makeText('2026 TREND', 90, 152, 28, gaeguFont, C.WHITE,
                          { textAlignHorizontal: 'CENTER' });
tagText.resize(220, 32);
f.appendChild(tagText);

// Category subtitle
f.appendChild(makeText('소비 & 라이프스타일', 90, 234, 32, gowunFont, C.PINK_800,
                       { letterSpacing: 2 }));

// Main headline — 3 lines, accent in middle of line 2
f.appendChild(makeText('어제 산 그거,', 90, 388, 115, gaeguFont, C.INK));

const l2a = makeText('사실', 90, 538, 115, gaeguFont, C.INK);
f.appendChild(l2a);
const l2b = makeText("'기분'", 90 + l2a.width + 10, 538, 115, gaeguFont, C.PINK_ACCENT);
f.appendChild(l2b);
f.appendChild(makeText('때문', 90 + l2a.width + 10 + l2b.width + 10, 538, 115, gaeguFont, C.INK));

const l3a = makeText('이었어요', 90, 688, 115, gaeguFont, C.INK);
f.appendChild(l3a);
f.appendChild(makeText('.', 90 + l3a.width, 688, 115, gaeguFont, C.PINK_ACCENT));

// Sub-copy
f.appendChild(makeText('필요해서 사던 시대는 끝.', 90, 884, 38, gowunFont, C.PINK_800));
f.appendChild(makeText("이제는 '이 기분'이 소비를 만든다", 90, 950, 38, gowunFont, C.PINK_800));

// Keyword + source
f.appendChild(makeCircle(104, 1204, 14, C.PINK_ACCENT));
f.appendChild(makeText('Feelconomy · 필코노미', 134, 1187, 34, gaeguFont, C.INK));
f.appendChild(makeText('트렌드코리아 2026 선정 핵심 키워드', 90, 1259, 24, gowunFont, C.PINK_800));

// SWIPE pill
f.appendChild(makeRect(840, 1200, 150, 56, C.INK, { cornerRadius: 28 }));
const swipe = makeText('SWIPE →', 840, 1212, 26, gaeguFont, C.PINK_50,
                       { textAlignHorizontal: 'CENTER' });
swipe.resize(150, 32);
f.appendChild(swipe);

return f.id;
```

## Page 2 recipe (Definition)

Frame at `(1180, 0)`. Same boilerplate, then:

```javascript
const f = figma.createFrame();
f.name = 'Page 02 — Definition';
f.resize(1080, 1350); f.x = 1180; f.y = 0;
f.fills = solidFill(C.BG); f.clipsContent = true;

f.appendChild(makeCircle(980, 120, 80, C.PINK_100, { opacity: 0.45 }));
f.appendChild(makeCircle(80, 1260, 100, C.PINK_100, { opacity: 0.35 }));

// Index header
f.appendChild(makeRect(90, 130, 76, 56, C.PINK_200, { cornerRadius: 28 }));
const idx = makeText('01', 90, 142, 28, gaeguFont, C.WHITE, { textAlignHorizontal: 'CENTER' });
idx.resize(76, 32);
f.appendChild(idx);
f.appendChild(makeText('필코노미가 뭔가요?', 184, 144, 26, gowunFont, C.PINK_800));

// Headline (3 lines, accent in line 2)
f.appendChild(makeText('기분(Feel)이', 90, 270, 100, gaeguFont, C.INK));
const h2a = makeText('곧', 90, 410, 100, gaeguFont, C.INK);
f.appendChild(h2a);
f.appendChild(makeText('경제(Economy)', 90 + h2a.width + 10, 410, 100, gaeguFont, C.PINK_ACCENT));
f.appendChild(makeText('가 되는 시대.', 90, 550, 100, gaeguFont, C.INK));

// Divider
f.appendChild(makeRect(90, 780, 900, 2, C.PINK_200, { opacity: 0.5 }));

// Before block (muted-pink accent first segment)
f.appendChild(makeText('지금까지 소비는', 90, 824, 34, gowunFont, C.INK));
const ba = makeText("'필요' 또는 '욕망'", 90, 884, 34, gowunFont, C.PINK_800);
f.appendChild(ba);
f.appendChild(makeText('에서 시작됐어요.', 90 + ba.width, 884, 34, gowunFont, C.INK));

// After block (bright accent first segment)
f.appendChild(makeText('2026년의 소비는', 90, 984, 34, gowunFont, C.INK));
const aa = makeText("'오늘 내 기분'", 90, 1044, 34, gowunFont, C.PINK_ACCENT);
f.appendChild(aa);
f.appendChild(makeText('에서 시작돼요.', 90 + aa.width, 1044, 34, gowunFont, C.INK));

// Highlight card with inline accent
f.appendChild(makeRect(90, 1180, 900, 120, C.PINK_50,
                       { cornerRadius: 28, stroke: C.PINK_200, strokeWeight: 2 }));
const hl = makeText('"이거 사면 ', 130, 1218, 32, gowunFont, C.INK);
f.appendChild(hl);
f.appendChild(makeText('기분 좋아질 것 같아"', 130 + hl.width, 1218, 32, gowunFont, C.PINK_ACCENT));

// Page number
const pn = makeText('02 / 04', 0, 1325, 22, gowunFont, C.PINK_800,
                    { textAlignHorizontal: 'RIGHT' });
pn.resize(990, 28); pn.x = 0;
f.appendChild(pn);

return f.id;
```

## Page 3 recipe (Five Patterns)

Frame at `(2360, 0)`. Five item cards stacked, last one gets accent background.

```javascript
const f = figma.createFrame();
f.name = 'Page 03 — Five Patterns';
f.resize(1080, 1350); f.x = 2360; f.y = 0;
f.fills = solidFill(C.BG); f.clipsContent = true;

f.appendChild(makeCircle(980, 120, 80, C.PINK_100, { opacity: 0.45 }));

// Index header
f.appendChild(makeRect(90, 130, 76, 56, C.PINK_200, { cornerRadius: 28 }));
const idx = makeText('02', 90, 142, 28, gaeguFont, C.WHITE, { textAlignHorizontal: 'CENTER' });
idx.resize(76, 32);
f.appendChild(idx);
f.appendChild(makeText('기분이 지갑을 여는 순간', 184, 144, 26, gowunFont, C.PINK_800));

// Headline (3 lines, last is accent)
f.appendChild(makeText('2026, 우리가', 90, 220, 78, gaeguFont, C.INK));
f.appendChild(makeText('사는 건 사실', 90, 320, 78, gaeguFont, C.INK));
f.appendChild(makeText("'이 5가지 기분'", 90, 420, 78, gaeguFont, C.PINK_ACCENT));

// Five cards — last is accent
const items = [
  ['01', '위로받고 싶을 때',        '— 향초, 입욕제, 부드러운 스킨케어',    false],
  ['02', '나에게 보상하고 싶을 때',  '— 디저트, 작은 사치, 컬렉터블 굿즈',    false],
  ['03', '설레고 싶을 때',         '— 신상 컬러, 한정판, 제철 아이템',      false],
  ['04', '안정감이 필요할 때',      '— 루틴 아이템, 정기구독, 리필템',       false],
  ['05', "'나다움'을 느끼고 싶을 때", '— 취향 브랜드, 소규모 커뮤니티템',      true],
];
const baseY = 640;
for (let i = 0; i < items.length; i++) {
  const [num, title, desc, isLast] = items[i];
  const ty = baseY + i * 126;
  const cardFill = isLast ? C.PINK_ACCENT : C.WHITE;
  const cardOpts = isLast
    ? { cornerRadius: 24 }
    : { cornerRadius: 24, stroke: C.PINK_100, strokeWeight: 2 };
  f.appendChild(makeRect(90, ty, 900, 110, cardFill, cardOpts));
  f.appendChild(makeCircle(150, ty + 55, 30, C.PINK_50));
  const numT = makeText(num, 120, ty + 38, 30, gaeguFont, C.PINK_ACCENT,
                        { textAlignHorizontal: 'CENTER' });
  numT.resize(60, 38);
  f.appendChild(numT);
  const titleColor = isLast ? C.WHITE : C.INK;
  const descColor = isLast ? C.PINK_50 : C.PINK_800;
  f.appendChild(makeText(title, 210, ty + 22, 32, gaeguFont, titleColor));
  f.appendChild(makeText(desc, 210, ty + 68, 21, gowunFont, descColor));
}

const pn = makeText('03 / 04', 0, 1325, 22, gowunFont, C.PINK_800,
                    { textAlignHorizontal: 'RIGHT' });
pn.resize(990, 28); pn.x = 0;
f.appendChild(pn);

return f.id;
```

## Page 4 recipe (CTA)

Frame at `(3540, 0)`. Big question + invitation copy + accent CTA box + footer.

```javascript
const f = figma.createFrame();
f.name = 'Page 04 — CTA';
f.resize(1080, 1350); f.x = 3540; f.y = 0;
f.fills = solidFill(C.BG); f.clipsContent = true;

f.appendChild(makeCircle(940, 180, 120, C.PINK_100, { opacity: 0.55 }));
f.appendChild(makeCircle(130, 1180, 160, C.PINK_100, { opacity: 0.4 }));
f.appendChild(makeCircle(900, 1100, 40, C.PINK_200, { opacity: 0.6 }));

// Index header (note: y=150 not 130 — slight offset on this page)
f.appendChild(makeRect(90, 150, 76, 56, C.PINK_200, { cornerRadius: 28 }));
const idx = makeText('03', 90, 162, 28, gaeguFont, C.WHITE, { textAlignHorizontal: 'CENTER' });
idx.resize(76, 32);
f.appendChild(idx);
f.appendChild(makeText('당신의 차례예요', 184, 164, 26, gowunFont, C.PINK_800));

// Question headline (3 lines, accent on line 2)
f.appendChild(makeText('오늘 당신은', 90, 305, 105, gaeguFont, C.INK));
const q2a = makeText('어떤', 90, 445, 105, gaeguFont, C.INK);
f.appendChild(q2a);
const q2b = makeText("'기분'", 90 + q2a.width + 10, 445, 105, gaeguFont, C.PINK_ACCENT);
f.appendChild(q2b);
f.appendChild(makeText('을', 90 + q2a.width + 10 + q2b.width + 10, 445, 105, gaeguFont, C.INK));
f.appendChild(makeText('사고 있나요?', 90, 585, 105, gaeguFont, C.INK));

// Invitation copy
f.appendChild(makeText("댓글로 '나의 기분 소비'를 남겨주세요.", 90, 790, 32, gowunFont, C.PINK_800));
f.appendChild(makeText('가장 공감되는 답변엔 답글로 인사드릴게요.', 90, 845, 32, gowunFont, C.PINK_800));

// CTA block (accent fill)
const ctaTop = 960;
f.appendChild(makeRect(90, ctaTop, 900, 260, C.PINK_ACCENT, { cornerRadius: 32 }));
const ctas = ['저장하고 다시 보기', '친구에게 공유하기', '팔로우하고 트렌드 받기'];
const itemGap = 75;
const firstY = ctaTop + 45;
for (let i = 0; i < 3; i++) {
  const iy = firstY + i * itemGap;
  f.appendChild(makeCircle(150, iy + 22, 22, C.PINK_50));
  // Checkmark — drawn as a vector polyline
  const check = figma.createVector();
  check.x = 142; check.y = iy + 14;
  await check.setVectorNetworkAsync({
    vertices: [{x: 0, y: 8}, {x: 6, y: 14}, {x: 18, y: 2}],
    segments: [{start: 0, end: 1}, {start: 1, end: 2}],
    regions: [],
  });
  check.strokes = solidFill(C.PINK_ACCENT);
  check.strokeWeight = 3;
  check.strokeCap = 'ROUND';
  check.strokeJoin = 'ROUND';
  f.appendChild(check);
  f.appendChild(makeText(ctas[i], 214, iy + 16, 30, gaeguFont, C.WHITE));
}

// Footer
f.appendChild(makeRect(90, 1252, 900, 2, C.PINK_200, { opacity: 0.5 }));
f.appendChild(makeCircle(104, 1295, 14, C.PINK_ACCENT));
f.appendChild(makeText('@your_brand', 134, 1278, 30, gaeguFont, C.INK));

const pn = makeText('04 / 04', 0, 1325, 22, gowunFont, C.PINK_800,
                    { textAlignHorizontal: 'RIGHT' });
pn.resize(990, 28); pn.x = 0;
f.appendChild(pn);

return f.id;
```

## Common pitfalls

1. **`console.log` output is not returned** from `Figma:use_figma`. To get values back, use `return JSON.stringify(...)` at the end of the code.
2. **`figma.currentPage` cannot be assigned**. Use `await figma.setCurrentPageAsync(page)` instead.
3. **Reading `.width` before `appendChild`** returns 0. Always append first.
4. **Setting `text.resize()` then `text.x`** can reset the alignment. Set `textAlignHorizontal` BEFORE `resize` if you want centered text.
5. **Each `use_figma` call is independent** — variables don't persist. Re-declare helpers and re-load fonts every time.
6. **Don't create components without checking the design system first** (per Figma:use_figma docs). For carousel use, plain frames are fine.
