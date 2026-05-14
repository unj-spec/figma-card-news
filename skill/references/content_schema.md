# Content schema — what to write for each page

The 4-page carousel follows a fixed narrative arc:
1. **Cover** — provocative hook
2. **Definition** — what the concept is
3. **Five patterns** — concrete examples
4. **CTA** — closing question + actions

Before generating any Figma code, prepare the full content as a structured object. Don't iterate inside Figma — each `use_figma` call is rate-limited and slow. Get the content right first.

## Full content object

```javascript
const content = {
  meta: {
    category: "소비 & 라이프스타일",
    tag: "2026 TREND",
    brand: "@your_brand",
    source: "트렌드코리아 2026 선정 핵심 키워드"
  },
  page1: {
    headline: [
      "어제 산 그거,",          // line 1, all ink
      ["사실", "ACCENT '기분'", "때문"],  // line 2 — see accent format below
      ["이었어요", "ACCENT ."]            // line 3
    ],
    subcopy: ["필요해서 사던 시대는 끝.", "이제는 '이 기분'이 소비를 만든다"],
    keyword: "Feelconomy · 필코노미"
  },
  page2: {
    index_label: "필코노미가 뭔가요?",
    headline: [
      "기분(Feel)이",
      ["곧", "ACCENT 경제(Economy)"],
      "가 되는 시대."
    ],
    before: {
      lead: "지금까지 소비는",
      tail: ["MUTED '필요' 또는 '욕망'", "에서 시작됐어요."]
    },
    after: {
      lead: "2026년의 소비는",
      tail: ["ACCENT '오늘 내 기분'", "에서 시작돼요."]
    },
    highlight: ["\"이거 사면 ", "ACCENT 기분 좋아질 것 같아\""]
  },
  page3: {
    index_label: "기분이 지갑을 여는 순간",
    headline: ["2026, 우리가", "사는 건 사실", "ACCENT '이 5가지 기분'"],
    items: [
      { title: "위로받고 싶을 때",        desc: "— 향초, 입욕제, 부드러운 스킨케어" },
      { title: "나에게 보상하고 싶을 때",  desc: "— 디저트, 작은 사치, 컬렉터블 굿즈" },
      { title: "설레고 싶을 때",          desc: "— 신상 컬러, 한정판, 제철 아이템" },
      { title: "안정감이 필요할 때",       desc: "— 루틴 아이템, 정기구독, 리필템" },
      { title: "'나다움'을 느끼고 싶을 때", desc: "— 취향 브랜드, 소규모 커뮤니티템" }
    ]
  },
  page4: {
    index_label: "당신의 차례예요",
    headline: [
      "오늘 당신은",
      ["어떤", "ACCENT '기분'", "을"],
      "사고 있나요?"
    ],
    invitation: ["댓글로 '나의 기분 소비'를 남겨주세요.",
                 "가장 공감되는 답변엔 답글로 인사드릴게요."],
    ctas: ["저장하고 다시 보기", "친구에게 공유하기", "팔로우하고 트렌드 받기"]
  }
};
```

## Accent format

When a line mixes colors, represent it as an array of segments, prefixing accent segments with `ACCENT ` and muted-pink segments with `MUTED `:
- `"plain text"` → INK color (default)
- `"ACCENT something"` → PINK_ACCENT (#D4537E, bright)
- `"MUTED something"` → PINK_800 (#993556, dusty)

This is just a notation convention — the build code splits on these prefixes when rendering. The actual Figma code uses separate `makeText()` calls per segment (see `build_patterns.md`).

## Hard rules

| Page | Field | Constraint |
|---|---|---|
| 1 | `headline` | 2–4 lines max. Each line < ~10 Korean chars. |
| 1 | `subcopy` | 1–3 lines. |
| 2 | `headline` | Exactly 3 lines. |
| 2 | `before` / `after` | Exactly 2 fields each (`lead` plain, `tail` mixed). |
| 3 | `items` | **Exactly 5 items.** The 5th is rendered with accent background. |
| 3 | items[i].title | < ~14 Korean chars (fits 32px Gaegu in 900px card with badge) |
| 3 | items[i].desc | < ~20 chars |
| 4 | `headline` | Exactly 3 lines. |
| 4 | `invitation` | Exactly 2 lines. |
| 4 | `ctas` | **Exactly 3 strings.** |

## Anti-patterns

- ❌ Emoji — Gaegu and Gowun Dodum don't have emoji glyphs. They render as boxes.
- ❌ More than 2 accent segments per page — destroys visual hierarchy.
- ❌ ALL CAPS Korean (e.g. "트렌드") — Korean has no case; it stays normal weight.
- ❌ Long English brand names in `tag` (>15 chars) — pill width auto-sizes but layout gets cramped.

## Generating new content for a different topic

When the user gives only a topic (e.g. "그린 트렌드"), use this template:
1. **page1.headline** — 3 lines. Provocative. Often a question or unexpected fact. Last word/line gets the accent.
2. **page2.headline** — defining sentence. Pattern: "[concept] is the era when [explanation]." Accent the key noun.
3. **page2.before/after** — contrast old vs new behavior. Old = MUTED, New = ACCENT.
4. **page2.highlight** — overheard-quote feel. "I'd buy this if it [outcome]" style.
5. **page3.items** — 5 specific examples. The 5th should be the strongest/most surprising (it's visually featured).
6. **page4.headline** — echo page 1's hook, but rephrased as a question to the reader.
7. **page4.ctas** — keep default 3 unless user asks otherwise; they work for most cases.
