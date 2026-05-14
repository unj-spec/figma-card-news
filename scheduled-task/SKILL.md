---
name: daily-cardnews-figma
description: 매일 오전 12시 K-뷰티/라이프스타일 트렌드 카드뉴스(Soft Geometry 4페이지) SVG 자동 생성
---

매일 오전 12시 자동 실행되는 카드뉴스 생성 태스크입니다. Soft Geometry 디자인 시스템(핑크 미니멀, Gaegu+Gowun Dodum)의 1080×1350 4페이지 인스타 캐러셀을 SVG+PNG로 생성합니다.

브랜드: @skinnscience (스킨케어 / K-뷰티)
워크스페이스: C:\Users\사무실-JW\ai\figma-card-news (bash 경로: /sessions/youthful-great-meitner/mnt/figma-card-news)
생성기 스크립트: generate_cardnews.py (PIL 기반, SVG+PNG 동시 출력)
한글 폰트: .fonts/ 폴더에 Gaegu-Bold.ttf, GowunDodum-Regular.ttf 사전 설치됨

## 워크플로우

### Step 1 — 오늘 날짜 확인
bash로 `date +%Y-%m-%d`를 실행해 오늘 날짜를 얻습니다(예: 2026-05-15).

### Step 2 — 이전 주제 확인 (중복 방지)
```bash
ls /sessions/youthful-great-meitner/mnt/figma-card-news/ | grep -E '^[0-9]{4}-[0-9]{2}-[0-9]{2}$'
```
각 날짜 폴더의 `content.json`을 읽어 `page1.keyword` 필드로 이미 다룬 주제를 파악합니다. 같은 주제 반복 금지.

### Step 3 — 트렌드 검색
WebSearch로 오늘의 K-뷰티/스킨케어/라이프스타일 트렌드를 검색합니다. 예시 쿼리:
- "2026년 K-뷰티 스킨케어 트렌드 키워드"
- "2026 라이프스타일 소비 트렌드"
- "K-beauty trend 2026 [현재 월 영문]"

### Step 4 — 4페이지 콘텐츠 작성 (JSON)

다음 스키마를 정확히 따릅니다. **하드룰 위반 시 레이아웃이 깨집니다:**

```json
{
  "meta": {
    "category": "K-뷰티 · 스킨케어",
    "tag": "2026 TREND",
    "brand": "@skinnscience",
    "source": "[출처 한 줄, 30자 이내]"
  },
  "page1": {
    "headline": ["1줄 문자열","2줄 문자열 또는 배열","3줄 문자열 또는 배열"],
    "subcopy": ["서브카피 1","서브카피 2"],
    "keyword": "[영문] · [한글]"
  },
  "page2": {
    "index_label": "[키워드]가 뭔가요?",
    "headline": ["1줄","2줄","3줄"],
    "before": { "lead": "지금까지 [분야]는", "tail": ["MUTED '대조 표현'", " 였어요."] },
    "after":  { "lead": "2026년의 [분야]는", "tail": ["ACCENT '핵심 변화'", " 예요."] },
    "highlight": ["\"앞부분 ", "ACCENT 강조 부분\""]
  },
  "page3": {
    "index_label": "[부제 14자 이내]",
    "headline": ["1줄","2줄","ACCENT '핵심 키워드'"],
    "items": [
      {"title": "[5개 정확히]", "desc": "— [짧은 설명]"}
    ]
  },
  "page4": {
    "index_label": "당신의 차례예요",
    "headline": ["1줄","2줄(배열 가능)","3줄"],
    "invitation": ["댓글로 ... 공유해주세요.","답글 약속 한 줄"],
    "ctas": ["저장하고 다시 보기","친구에게 공유하기","@skinnscience 팔로우"]
  }
}
```

**하드룰:**
- page1.headline: 2-4줄, 각 줄 한글 10자 미만 (115px 폰트라 큼)
- page2.headline: 정확히 3줄 (100px)
- page2.before.tail / after.tail: 첫 세그먼트에 MUTED/ACCENT 프리픽스
- page3.items: **정확히 5개**, title 14자 미만, desc 20자 미만 — 5번째는 자동으로 핑크 강조
- page4.headline: 정확히 3줄 (105px)
- page4.invitation: 정확히 2줄
- page4.ctas: 정확히 3개

**accent 표기법:**
- 배열로 만들고 강조 세그먼트 앞에 `"ACCENT "`(밝은 핑크) 또는 `"MUTED "`(다크 핑크) 프리픽스
- 페이지당 ACCENT는 1-2회만 (절제가 핵심)
- 이모지 금지 (한글 폰트가 지원 안함)

### Step 5 — 파일 저장 및 생성

bash 실행:

```bash
DATE=$(date +%Y-%m-%d)
DIR="/sessions/youthful-great-meitner/mnt/figma-card-news/$DATE"
mkdir -p "$DIR"
# content.json 작성
cat > "$DIR/content.json" << 'JSON'
[작성한 JSON 내용을 여기에 정확히]
JSON
# SVG + PNG 동시 생성
cd /sessions/youthful-great-meitner/mnt/figma-card-news
python3 generate_cardnews.py "$DATE" "$DATE/content.json"
ls -la "$DIR/"
```

### Step 6 — 폰트 누락 시 폴백 (드물게 필요)

`generate_cardnews.py` 실행이 폰트 경고를 출력하면(`WARNING: fonts not found`) 다음으로 재설치:
```bash
mkdir -p /tmp/fonts && cd /tmp/fonts && npm init -y >/dev/null 2>&1 && \
npm install @expo-google-fonts/gaegu @expo-google-fonts/gowun-dodum >/dev/null 2>&1
DIR=/sessions/youthful-great-meitner/mnt/figma-card-news/.fonts
mkdir -p "$DIR"
cp /tmp/fonts/node_modules/@expo-google-fonts/gaegu/700Bold/Gaegu_700Bold.ttf "$DIR/Gaegu-Bold.ttf"
cp /tmp/fonts/node_modules/@expo-google-fonts/gowun-dodum/400Regular/GowunDodum_400Regular.ttf "$DIR/GowunDodum-Regular.ttf"
# 그 다음 Step 5 재실행
```

### Step 7 — 결과 제시

`mcp__cowork__present_files`로 4개 PNG(미리보기용)와 4개 SVG(Figma 임포트용)를 보여줍니다.

최종 메시지:
1. 오늘 다룬 트렌드 키워드와 한 줄 요약
2. 4개 PNG + 4개 SVG 위치
3. Figma 사용 팁: SVG를 드래그하면 한글 폰트 자동 인식

## 주의사항

- **디자인 토큰(컬러, 폰트, 위치)은 절대 변경하지 않습니다.** 콘텐츠만 갈아끼웁니다.
- `generate_cardnews.py`는 수정 금지.
- 같은 주제 반복 금지 — 이전 폴더의 keyword 필드 확인 필수.
- 검색 결과를 그대로 베끼지 말고 매력적인 한국어 카피로 다시 씁니다.
- 어조: 친근하고 인사이트풀, 트렌드 코리아 책 같은 톤.
