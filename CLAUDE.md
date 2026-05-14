# CLAUDE.md — 미래 Claude 세션을 위한 컨텍스트 메모리

이 문서는 이 저장소를 열어 작업하게 될 미래의 Claude(나 자신 또는 다른 Claude 인스턴스)에게 전달하는 메모리입니다. 작업 배경, 결정 이유, 주의사항을 미리 알려줍니다.

## 프로젝트 한 줄 요약

매일 자정에 K-뷰티/라이프스타일 트렌드를 검색해 4페이지 인스타 캐러셀(@skinnscience 브랜드)을 SVG+PNG로 자동 생성하는 시스템.

## 사용자 컨텍스트

- **이름**: JW
- **이메일**: business@skinnscience.com
- **브랜드**: @skinnscience (스킨케어 회사, Ladolf의 자회사 또는 라인일 가능성)
- **목표**: 매일 인스타그램에 올릴 트렌드 카드뉴스를 자동으로 받기 + Figma에서 후편집 가능

## 핵심 결정 사항과 그 이유

### 1. Figma 직접 생성 ❌ → SVG+PNG 파일 출력 ✅
- 원래는 `skill/SKILL.md`의 안내대로 Figma Plugin API를 통해 편집 가능한 노드를 직접 만들려고 했음
- **Figma Starter 플랜의 MCP 호출 한도**가 너무 빡빡해서(세션당 ~5-10회) 4페이지 만들기 전에 막힘
- 절충안: SVG/PNG 파일을 출력하고 사용자가 Figma에 드래그 (Figma가 한글 폰트 자동 인식하므로 텍스트 편집 가능)
- 빈 Figma 파일 1개는 생성됨: https://www.figma.com/design/5aIGjuDEws33LZo6W4Qvd6 (사용 안 함, 참고용)

### 2. PIL 기반 v2 vs SVG-only v1
- 첫 버전: SVG만 출력, 한글 너비를 "추정"으로 계산 → accent 글자가 겹치거나 갈라짐
- 두 번째 버전(현재): **PIL의 실제 폰트 메트릭으로 측정** → 정확한 layout
- 그리고 SVG와 PNG를 동시 생성 (cairosvg 폴백 불필요)

### 3. 폰트 위치: `.fonts/` 워크스페이스 영구 저장
- Claude 샌드박스는 세션마다 초기화되므로 `~/.local/share/fonts/`만 쓰면 매일 다시 설치 필요
- 워크스페이스 폴더(`.fonts/`)는 영구적이므로 한 번 받으면 끝
- 생성기 스크립트는 `.fonts/` → `~/.local` → `/usr/share/fonts` 순으로 탐색

### 4. 폰트 출처: `@expo-google-fonts` npm 패키지
- GitHub/gstatic 직접 다운로드는 Claude 샌드박스 프록시가 차단
- npm 레지스트리는 허용되므로 `@expo-google-fonts/gaegu`, `@expo-google-fonts/gowun-dodum`을 사용
- 둘 다 TTF 파일을 포함하므로 fontconfig에 바로 등록 가능

### 5. Edit/Write 도구의 큰 파일 truncation 이슈
- `generate_cardnews.py`처럼 큰 Python 파일을 Write/Edit로 저장하면 중간에 잘릴 때가 있음 (Windows mount 경로에서)
- 해결: **bash의 heredoc**(`cat > file << 'EOF' ... EOF`)으로 쓰면 안 잘림
- 이슈가 또 발생하면 같은 방식으로 우회

## 디자인 시스템 (Soft Geometry)

**`skill/references/design_system.md`를 항상 우선 참조.** 핵심만 요약:

| 토큰 | HEX | 용도 |
|---|---|---|
| BG | #FDF4F7 | 배경 |
| PINK_ACCENT | #D4537E | 메인 강조 (페이지당 1-2회만) |
| PINK_800 | #993556 | 서브타이틀 (다크 핑크) |
| INK | #4B1528 | 메인 텍스트 |

폰트: Gaegu Bold (헤드라인) + Gowun Dodum (본문)

## 콘텐츠 작성 규칙

`skill/references/content_schema.md` 참조. 핵심 하드룰:
- page3.items는 **정확히 5개** (5번째는 자동 핑크 강조)
- page2.headline, page4.headline은 **정확히 3줄**
- 이모지 금지 (폰트가 지원 안 함)
- ACCENT는 페이지당 1-2회만 (절제가 핵심)

## 자주 하게 될 작업과 처리법

### "오늘 카드뉴스 만들어줘"
1. `date +%Y-%m-%d`로 오늘 날짜 확인
2. `ls` 후 기존 폴더의 keyword 확인 (중복 회피)
3. WebSearch로 트렌드 조사
4. JSON 작성 → `generate_cardnews.py [날짜] [날짜]/content.json` 실행
5. `present_files`로 결과 제시

### "[주제]로 카드뉴스 만들어줘"
1. 주제에 맞는 4페이지 콘텐츠 JSON 작성
2. `generate_cardnews.py` 실행
3. 결과 제시

### "다른 PC에서 이어서 하려면?"
- 이 저장소를 clone
- Claude 앱 설치 + 같은 계정 로그인
- 워크스페이스로 폴더 선택
- 스케줄 태스크 재생성 ("scheduled-task/SKILL.md 내용으로 매일 자정 스케줄 만들어줘")

### "디자인 톤을 바꿔줘"
- `generate_cardnews.py`의 `C = {...}` 색상 토큰만 수정하면 색상 변경 가능
- 폰트 변경은 `.fonts/`에 새 TTF 넣고 `find_font()` 후보 추가
- **전체적인 톤은 바꾸지 말 것** — 사용자가 명시적으로 요청할 때만

### "Figma에 직접 그려줘"
- Figma 플랜이 Professional 이상으로 업그레이드됐는지 먼저 확인
- 됐으면 `skill/SKILL.md`의 워크플로우 사용
- 안 됐으면 SVG 파일 출력 방식 제안

## 절대 하지 말 것

- ❌ `generate_cardnews.py`의 디자인 토큰(컬러, 폰트, 위치) 마음대로 변경
- ❌ 이전 폴더의 콘텐츠 덮어쓰기
- ❌ 같은 주제 반복 (keyword 필드로 확인 필수)
- ❌ 사용자 컨펌 없이 스케줄 태스크 수정 또는 삭제
- ❌ Figma Starter 플랜에서 무리한 API 호출 (~5-10회 한도 있음)

## 트렌드 검색 팁

- 화해(hwahae.co.kr) — K-뷰티 트렌드 리포트의 정석
- KOTRA 해외시장뉴스 — 해외 트렌드 관점
- 얼루어 코리아, 보그 — 잡지 시점 트렌드
- 트렌드 코리아 책 시리즈 — 매년 김난도 교수 팀 발표

검색 쿼리 패턴: "2026년 [분야] 트렌드 키워드" "[분야] trend 2026 K-beauty"

## 참고 링크

- Figma 빈 파일 (사용 안 함): https://www.figma.com/design/5aIGjuDEws33LZo6W4Qvd6
- 저장소: https://github.com/unj-spec/figma-card-news
- 스케줄 태스크 정의: `scheduled-task/SKILL.md`
- 원본 스킬: `skill/SKILL.md`

## 마지막 업데이트

2026-05-14 — 초기 셋업 완료, 첫 카드뉴스(Skinimalism) 생성, 매일 자정 스케줄 작동 중.
