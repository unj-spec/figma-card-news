# Figma Card News — Soft Geometry

매일 K-뷰티/라이프스타일 트렌드를 4페이지 인스타그램 캐러셀(1080×1350)로 자동 생성하는 시스템입니다. Claude(Cowork 모드) 스케줄 태스크가 매일 자정에 실행되어, 트렌드 검색 → 콘텐츠 작성 → SVG/PNG 동시 출력까지 자동으로 처리합니다.

브랜드: **@skinnscience** (스킨케어 / K-뷰티)
디자인 시스템: **Soft Geometry** (핑크 미니멀 + Gaegu 손글씨 헤드라인 + Gowun Dodum 본문)

## 구조

```
figma-card-news/
├── README.md                # 이 파일
├── CLAUDE.md                # 미래 Claude 세션을 위한 메모리/컨텍스트
├── generate_cardnews.py     # PIL 기반 SVG+PNG 생성기 (이게 핵심)
├── .fonts/                  # 한글 폰트 (Gaegu, Gowun Dodum) — 워크스페이스 영구 저장
│   ├── Gaegu-Bold.ttf
│   ├── Gaegu-Regular.ttf
│   └── GowunDodum-Regular.ttf
├── skill/                   # card-news-figma 스킬 원본 (Figma API 직접 그리기 버전)
│   ├── SKILL.md
│   └── references/
│       ├── build_patterns.md
│       ├── content_schema.md
│       └── design_system.md
├── scheduled-task/          # 매일 오전 12시 자동 실행 스케줄 태스크 정의
│   └── SKILL.md
├── 2026-05-14/              # 날짜별 출력 폴더
│   ├── content.json         # 그날의 콘텐츠 JSON
│   ├── page1.svg ~ page4.svg
│   └── page1.png ~ page4.png
└── .gitignore
```

## 빠른 시작 — 새 카드뉴스 만들기

1. `2026-05-15/content.json` 같은 콘텐츠 파일 작성 (스키마는 `skill/references/content_schema.md` 또는 `scheduled-task/SKILL.md` 참조)
2. 다음 실행:
   ```bash
   python3 generate_cardnews.py 2026-05-15 2026-05-15/content.json
   ```
3. 같은 폴더에 `page1.svg`, `page1.png` ~ `page4.svg`, `page4.png` 8개 파일 생성됨

## 디자인 시스템 핵심

### 색상 팔레트
| 토큰 | HEX | 용도 |
|---|---|---|
| BG | `#FDF4F7` | 배경 |
| PINK_50 | `#FBEAF0` | 하이라이트 카드, 배지 |
| PINK_100 | `#F4C0D1` | 카드 보더, 큰 장식 원 |
| PINK_200 | `#ED93B1` | 인덱스 핀, 작은 원, 디바이더 |
| PINK_ACCENT | `#D4537E` | **메인 강조 — 페이지당 1-2회만** |
| PINK_800 | `#993556` | 서브타이틀, 부드러운 본문 |
| INK | `#4B1528` | 메인 텍스트 |

### 폰트
- **Gaegu Bold** — 모든 헤드라인, 인덱스, CTA, 브랜드명
- **Gowun Dodum** — 본문, 라벨, 캡션

### 페이지 구성
1. **Cover** — 자극적인 훅, 키워드 소개
2. **Definition** — 컨셉 정의, before/after 대비, 인용구
3. **Five Patterns** — 5개 구체적 예시 (5번째는 자동 강조)
4. **CTA** — 마무리 질문 + 3개 액션

## 매일 자동 실행

Claude Cowork 모드의 스케줄 태스크가 매일 **오전 12시 01분**에 실행됩니다.
태스크 정의: `scheduled-task/SKILL.md` 또는 `C:\Users\사무실-JW\Documents\Claude\Scheduled\daily-cardnews-figma\SKILL.md`

워크플로우:
1. 오늘 날짜 확인
2. 이전 폴더의 `keyword`로 중복 주제 자동 회피
3. 웹 검색으로 그날의 K-뷰티/라이프스타일 트렌드 조사
4. 4페이지 콘텐츠 JSON 작성
5. `generate_cardnews.py` 실행 → SVG + PNG 출력
6. 사용자에게 결과 제시

## 왜 SVG + PNG인가? (Figma 직접 생성 안 함)

원래 계획은 Figma Plugin API를 통해 Figma 파일에 직접 편집 가능한 노드를 만드는 것이었습니다(`skill/SKILL.md` 참조). 하지만 **Figma Starter 플랜의 MCP 호출 한도**가 너무 빡빡해서(세션당 5-10회 정도), 매일 자동 실행이 불가능했습니다. 그래서 다음 절충안을 채택했습니다:

- **SVG** → Figma에 드래그하면 편집 가능한 텍스트로 들어감 (Figma가 Gaegu/Gowun Dodum을 자동 인식)
- **PNG** → 인스타에 바로 업로드 가능

## 다른 PC로 옮기기

1. 이 저장소를 새 PC에 clone:
   ```bash
   git clone https://github.com/unj-spec/figma-card-news.git
   ```
2. 새 PC에 Claude 앱 설치 + 같은 계정(`business@skinnscience.com`)으로 로그인
3. Claude에서 이 폴더를 워크스페이스로 선택
4. 스케줄 태스크 재생성:
   - Claude에게 "scheduled-task/SKILL.md 내용으로 매일 오전 12시 스케줄 만들어줘"
   - 또는 사이드바의 Scheduled 섹션에서 수동 추가

자세한 설명은 `CLAUDE.md` 참조.

## 의존성

- Python 3 + Pillow (`pip install Pillow`)
- 한글 폰트는 `.fonts/` 폴더에 포함 (별도 설치 불필요)
- Claude Cowork 모드 (스케줄링용, 선택)

## 사용 예시 결과

`2026-05-14/` 폴더 참고 — "Skinimalism · 스키니멀리즘" 주제로 만든 첫 카드뉴스.
