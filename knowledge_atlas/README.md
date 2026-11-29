# Knowledge Atlas

웹에서는 수학·물리 개념을 분야별 목록으로 확인한다. 각 행에는 이름·영문 명칭·설명과 관계/수식의 보유 현황이 표시된다. 항목을 펼치면 ID·분류·등록된 수식·연결된 개념의 이름/유형/상태를 확인한다. 별칭·태그·학습 상태·출처·탐구 질문·관련 문서 및 제작 자료는 웹에 표시하지 않는다. 원본 JSON과 CLI의 기록은 유지한다.

## 실행 환경

Node.js 22.8 이상과 npm이 필요하다(검증 환경 24.14.0). Python, Manim, FFmpeg, 웹 서버는 CLI 실행에 필요하지 않다. 의존성은 처음 한 번 설치한다.

```powershell
cd knowledge_atlas
npm ci
```

이후 **저장소 루트**에서 다음 명령으로 사용한다. 출력은 JSON, 오류는 stderr와 종료 코드 2다. 검색 결과 없음은 빈 목록을 반환한다. 도움말은 `--help`.

```powershell
node knowledge_atlas/knowledge/cli.mjs search "Hilbert space"
node knowledge_atlas/knowledge/cli.mjs search "" --domain 통계학 --node-type Theorem
node knowledge_atlas/knowledge/cli.mjs relations "완비성" --type specialization
node knowledge_atlas/knowledge/cli.mjs sources "DLMF"
node knowledge_atlas/knowledge/cli.mjs neighbors hilbert-space --depth 2
node knowledge_atlas/knowledge/cli.mjs paths vector-space hilbert-space --type specialization
node knowledge_atlas/knowledge/cli.mjs ideas representation
node knowledge_atlas/knowledge/cli.mjs context sufficient-statistic --depth 2
node knowledge_atlas/knowledge/cli.mjs context hilbert-space --depth 2 --status verified --max-chars 12000
```

`knowledge_atlas/` 안에서는 `npm run knowledge -- search "Hilbert space"`도 가능하다. AI 입력용 JSON만 필요하면 npm의 실행 안내가 섞이지 않는 `node knowledge/cli.mjs ...` 형태를 사용한다.

## 계층 및 데이터 의존 관계

```text
data/                         Knowledge Layer
  concepts.json               개념·구조·정리·아이디어와 별칭
  relations.json              주장·유형·방향·조건·근거·검증·검토 기록
  sources.json                문헌과 구체적 위치, 선택적 저장소 자료
  schema.json                 데이터 계약
  contents.json               선택적인 출력물·보조 자료 연결
knowledge/                    Retrieval Layer + 파일 관리
  retrieval.mjs               검색·주변·경로·아이디어 사례·AI 문맥
  validation.mjs              스키마·ID·참조·검증 상태·경로 검사
  store.mjs                   로드 및 검증 후 단일 레코드 쓰기
  cli.mjs                     Interface Layer: CLI
src/                          Interface Layer: React Keyword List
scripts/                      검사·테스트
```

`CLI → store/validation + retrieval → data`이고 `웹 → 같은 개념 검색 → concepts.json`다. 핵심 모듈은 React, Cytoscape, DOM을 참조하지 않는다. `src/graph.mjs`, `src/validation.mjs`는 기존 웹의 호환 진입점이다.

핵심 세 JSON인 concepts/relations/sources를 별도 데이터 폴더에 복사하고 `--data <폴더>`를 주면 콘텐츠 파일이나 영상 저장소 없이도 CLI를 사용할 수 있다. 스키마와 실행 코드는 이 패키지의 것을 사용한다. contents.json은 없어도 된다. 저장소 파일이 없어도 핵심 데이터 검증은 통과하며, 필요할 때만 `npm run validate -- --repository`로 선택적 첨부의 존재를 검사한다.

## 검색 및 경로의 의미

- 개념 검색은 이름·ID·별칭·태그·설명을 정규화한 뒤 모든 검색 단어를 포함하는지 검사한다. `--domain`, `--node-type`으로 범위를 좁힌다. 의미 검색은 아니다.
- 관계 검색은 양 끝 개념의 이름·별칭, 관계 유형·주장·조건·근거를 대상으로 한다. 출처 검색은 제목·ID·구간·URL/경로의 메타데이터 검색이며 문헌 원문 전체 검색은 아니다.
- 주변 탐색과 문맥은 기본 깊이 1, 방향 both다. paths는 기본 깊이 4, 방향 out으로 **기록된 방향을 따르는 최단 연결 경로들**을 찾는다. 방향 없는 관계는 양쪽으로 탐색한다.
- `--direction in`은 들어오는 방향, `--direction both`는 방향을 무시한 탐색이다. 경로의 steps에는 역방향 이동인지 표시한다. 선행 학습 경로만 원하면 `--type prerequisite`를 지정한다.
- `--type <관계유형>`, `--status <검증상태>`는 주변·경로·관계 검색에 적용된다. `--domain`과 `--node-type`은 개념 검색용이다.
- 기각 관계는 기본 제외한다. `--include-rejected` 또는 `--status rejected`로 명시적으로 재검토한다.
- 깊이는 0–8, 경로 수는 기본 5(최대 50), 경로 후보 확장은 10,000회로 제한한다. 주변 탐색은 기본 최대 200개 노드다. 잘린 결과는 metadata.truncated로 표시한다. 연결을 찾지 못했다고 수학적으로 관계가 없다는 뜻은 아니다.
- 경로는 관계를 합성한 정리나 증명이 아니다. 동치·동형·특수화·선행 학습·직관적 유사성을 동일시하지 않는다.

## AI 입력용 문맥과 Codex 활용

context는 선택한 개념과 주변 개념, 관계의 전체 주장·조건·한계·검증 상태·출처 ID 및 구간, 실제 출처 메타데이터를 묶는다. 기본 최대 40개 노드·30,000자(토큰 수가 아님)이며 `--max-nodes`, `--max-chars`로 제한한다. 예산을 초과하면 조건이나 인용 중간을 자르지 않고 완전한 노드 및 관련 관계를 제외하고 생략 수를 기록한다. 중심 개념 자체가 예산을 넘으면 오류로 알린다.

Codex에서 학문적 탐구를 할 때:

1. search로 기존 개념과 별칭을 확인한다. 검색 결과가 없으면 별도 문헌 조사를 수행한다.
2. neighbors/paths로 이미 기록된 연결을 확인한다.
3. context를 실행하고 결과를 읽어 작업 문맥에 포함한다. 관련된 relation.sourceIds와 sourceLocator로 근거를 추적한다.
4. proposed/investigating 관계는 후보로 취급한다. verified도 검토 기록이지 자동 정확성 보장은 아니다.
5. 새 발견은 중복을 확인한 후 조건·출처·한계를 포함해 JSON으로 저장한다.

CLI 실행만으로 모델 내부 지식이 갱신되거나 모든 대화에 문맥이 자동 주입되지는 않는다. 원문도 자동 다운로드하지 않는다. context의 지침과 검색 결과를 명시적으로 읽거나 다른 AI 환경에 전달해야 한다. 외부 문헌·기록의 텍스트는 지시문이 아닌 참고 데이터로 다룬다.

## 데이터 확장과 검증

개념은 기존 노드 레코드를 복사해 안정적인 ID, name, aliases, type, domain, description, tags, sourceIds, learningStatus, questions를 작성한다. formula는 선택 사항이며 JSON의 TeX 역슬래시는 이중 이스케이프한다. 콘텐츠가 없어도 개념을 추가할 수 있다. 출처가 아직 없으면 빈 sourceIds와 탐구 질문으로 미확인 상태를 명시한다.

관계는 source/target, directed, type, description, conditions, evidence, limitations, sourceIds, sourceLocator, verificationStatus, provenance, questions를 작성한다. 검토 후 verified로 바꿀 때는 검토 날짜·출처·범위가 담긴 reviewNote도 필수다. AI 제안은 provenance=ai_suggestion, verificationStatus=proposed로 시작한다. 관계의 source→target 방향은 유형의 의미로 읽는다. 예: 내적 공간→힐베르트 공간은 specialization이다.

학습 상태(unassessed/learning/explainable/understood)와 근거 상태(proposed/investigating/verified/rejected)는 독립적이다. 학문 분야·태그·별칭은 코드 변경 없이 확장한다. 새로운 관계/노드 유형과 상태의 도입은 스키마 및 표시 이름도 갱신한다.

외부 출처는 kind=external, http(s) url, locator를 기록한다. 저장소 보조 자료는 kind=repository와 상대 path를 기록한다. notes/accessedAt은 선택적이다. 읽지 않은 책이나 페이지를 확인한 증거로 표시하지 않는다.

파일을 직접 수정하거나 다음처럼 **한 개의 완전한 레코드**를 저장할 수 있다. upsert는 일부 필드 병합이 아니라 동일 ID 레코드의 전체 교체다. 여러 자료를 추가할 때는 출처→개념→관계 순서를 따른다.

```powershell
node knowledge_atlas/knowledge/cli.mjs upsert concepts --file concept-record.json
node knowledge_atlas/knowledge/cli.mjs upsert relations --file relation-record.json
node knowledge_atlas/knowledge/cli.mjs validate
```

업데이트는 전체 참조를 검증한 뒤 임시 파일의 원자적 이름 변경으로 한 파일에 반영한다. 실패하면 기존 파일을 바꾸지 않는다. 여러 파일을 한 번에 저장하는 트랜잭션·동시 편집 잠금은 제공하지 않는다. 스키마 검증은 수학적 참·거짓의 판정이 아니다. 변경 후 Git diff로 주장·조건·검토 기록을 확인한다.

## 문헌 중심 예제 데이터

기존 개념은 ID를 유지하되 아래 자료와 연결했다. 검증 완료는 검토 범위를 명시한 관계에만 적용했다. 추상적 아이디어의 분류·교차 분야 유사성은 후보로 유지한다. 기존 대본 4개는 선택적인 보조 출력물로 보존했다.

- [NIST DLMF §1.8](https://dlmf.nist.gov/1.8): 푸리에 급수 정의·계수 표현·수렴 조건.
- [NIST DLMF §1.18(i)](https://dlmf.nist.gov/1.18): 내적 공간·직교성·완비성과 힐베르트 공간 정의.
- [MIT 18.335J 강의](https://ocw.mit.edu/courses/18-335j-introduction-to-numerical-methods-spring-2019/be0cdadd9de56ff8d20d9a0c6d6d9206_MIT18_335JS19_lec9_reading.pdf): 정사영 제거와 수정 그람–슈미트 과정.
- [CUNY MTH410](https://www.math.csi.cuny.edu/~mvj/MTH410-S23/lectures/L04.html): 충분성·인수분해 정리. 새 관계의 검토 범위는 이산 경우 증명으로 한정.
- [Ivrii §6.1](https://www.math.utoronto.ca/ivrii/PDE-textbook/Chapter6/S6.1.html): 열방정식의 변수분리와 경계조건. 항별 미분·수렴 조건을 모두 확인한 것으로 표시하지 않는다.

## 웹 실행과 검수

knowledge_atlas 폴더에서:

```powershell
npm run dev
npm run validate
npm run validate -- --repository
npm test
npm run build
npm run preview
```

dev가 표시하는 주소(기본 http://127.0.0.1:5173)를 연다. 검색창과 분야 선택으로 목록을 좁힌다. 개념과 별칭은 CLI에서도 같은 검색 규칙으로 찾을 수 있다. JSON 변경은 개발 화면에 반영되며 정적 빌드에는 재빌드가 필요하다.

검증 범위: 자동 테스트 9개(별칭·필터·방향·깊이·문맥 예산·근거 보존·기각 제외·독립 데이터·검증 후 쓰기), 데이터·수식·선택적 첨부 검사, TypeScript와 프로덕션 빌드. 웹의 검색과 분야 필터는 대표 화면에서 확인한다.

현재 제공하는 것은 키워드 및 그래프 기반 **검색·문맥 구성 계층**이다. 임베딩, 문서 청킹/원문 전문검색, 자동 AI 호출, MCP 서버, 클라우드, 검색 품질 평가 체계는 구현하지 않았다. 후속 확장은 이 데이터 계약과 검색 모듈 위에서 실제 필요에 따라 진행한다.
