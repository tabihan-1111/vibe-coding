# Car Picker Quiz – 설계 문서

## 1. 목표
- 스크랩한 자동차 이미지(`*.jpg`)를 사용해 브라우저에서 즐길 수 있는 Streamlit 기반 자동차 퀴즈 앱을 만든다.
- 각 퀴즈는 차량 이미지를 한 장 보여주고, 제조사와 모델명을 맞히도록 한다. 연식은 정답 설명과 통계에 활용하되 기본 정답 문자열은 `제조사 모델명` 형식으로 표기한다.
- 10개의 보기 중 1개는 정답, 9개는 오답이며, 오답은 가능한 한 혼동되기 쉬운 차량으로 구성한다.
- 퀴즈는 세션 동안 점수를 추적하고, 정답률·연속 정답 등을 요약한다.

## 2. 요구 사항
- **UI**: Streamlit 사용, 한 화면에서 이미지·선택지·점수 표시.
- **데이터 파싱**: 이미지 파일명은 GitHub 스크래퍼 포맷(`Make_Model_Year_…`)을 기반으로 한다. 제조사, 모델명, 연식을 정확히 추출해 메모리에 적재한다.
- **보기 구성**: 정답 외 9개의 오답.
  - 우선순위: 동일 제조사 다른 모델 → 동일 모델 다른 연식 → 동일 차급 추정 → 랜덤.
- **점수 체계**:
  - 정답: +1 점.
  - 오답: 0 점, 해설로 올바른 `제조사 모델명 (연식)` 제공.
  - 선택 시간 기록은 추후 확장을 위해 저장만 한다.
- **세션 관리**: Streamlit `st.session_state` 사용. 최근 출제된 이미지는 일정 개수(예: 20) 동안 재사용 금지.
- **확장성**: 추후 연식까지 맞히는 모드, 난이도 옵션, 타이머 도입 등을 고려하여 구조화.

## 3. 시스템 구성
```
car_picker/
├── DESIGN.md                # 설계 문서
├── app.py                   # Streamlit UI 엔트리 포인트
├── game_logic.py            # 문제/선택지 생성과 세션 점수 계산
├── data/
│   ├── __init__.py
│   ├── build_index.py       # 이미지 메타데이터 인덱스 생성 스크립트
│   └── index.json           # 파싱된 이미지 메타데이터 (자동 생성)
├── utils/
│   ├── __init__.py
│   └── parser.py            # 파일명 → 제조사·모델·연식 파싱 로직
├── requirements.txt         # 의존성 (streamlit 등)
└── *.jpg                    # 원본 이미지들 (이미 존재)
```

### 3.1 데이터 인덱싱
- `python -m car_picker.data.build_index --image-dir "."` 실행 시:
  1. 지정된 경로의 모든 `.jpg` 순회.
  2. `parser.parse_filename` 호출 → `make`, `model`, `year`, `display_name`.
  3. 파싱 실패 항목은 로그로 알리고 제외.
  4. 파싱 성공 항목을 `data/index.json`에 저장.
     ```json
     {
       "generated_at": "ISO8601",
       "images": [
         {
           "file": "Acura_ILX_2013_....jpg",
           "make": "Acura",
           "model": "ILX",
           "year": 2013,
           "display_name": "Acura ILX",
           "extra": { "raw_tokens": [...] }
         }
       ]
     }
     ```
  5. 추가로 빠른 검색을 위해 `make→indices`, `model→indices` 맵을 메모리에서 구축한다(파일 저장 X).

### 3.2 문제 생성 로직 (`game_logic.py`)
1. 인덱스를 메모리에 로딩 (`load_index`).
2. 랜덤으로 정답 하나 선택 (세션 중 최근 사용 이미지 목록과 중복이면 재추첨).
3. 오답 후보 풀 구성:
   - 동일 제조사 다른 모델 (`make_but_diff_model`).
   - 동일 모델 다른 연식 (`same_model_diff_year`).
   - 동일 차급 추정용으로 `parser`가 추출한 원시 토큰 사용.
4. 부족한 경우 전체 풀에서 랜덤 샘플 추가.
5. 총 10개 후보로 구성 후 셔플, 정답 인덱스/정답 텍스트 반환.

### 3.3 Streamlit UI (`app.py`)
- 좌측/상단: 현재 점수, 정답률, 연속 정답.
- 중앙: 차량 이미지 (`st.image`).
- 하단: 10개의 버튼 (`st.columns` 활용) → 선택 시 `session_state` 갱신.
- 결과 표시: 정답/오답 피드백 + 다음 문제 버튼.
- 추가 정보: 정답 차량의 연식·기본 사양(필요 시 파일명 토큰 일부) 표시.
- 세션 초기화 버튼 제공.

## 4. 데이터 파서 (`utils/parser.py`)
- 정규식: `^(?P<make>[A-Za-z]+)_(?P<model>[A-Za-z0-9]+)_(?P<year>\d{4})_.*\.jpg$`
- `_` 기준으로 토큰 분리, 모델에 다단어가 있을 경우 하이픈/대문자로 보정.
- 예외:
  - 모델 이름에 숫자·하이픈 포함 가능 (예: `CX-5`, `F-150`).
  - 제조사/모델명 대소문자 보정(첫 글자 대문자).
- 파싱 실패 시 `None` 반환하고 빌드 스크립트에서 제외.

## 5. 점수 및 세션 상태
- `session_state` 구조 예:
  ```python
  st.session_state.setdefault("score", 0)
  st.session_state.setdefault("total_questions", 0)
  st.session_state.setdefault("correct_streak", 0)
  st.session_state.setdefault("history", [])
  st.session_state.setdefault("recent_ids", deque(maxlen=20))
  ```
- 응답 후:
  - 정답이면 점수 +1, 연속 정답 +1.
  - 오답이면 연속 정답 0으로 초기화.
  - `history`에 `{file, correct, selected, elapsed_ms}` 추가.

## 6. 실행 흐름
1. **인덱스 생성**  
   `python -m car_picker.data.build_index --image-dir "."`  
   (필요 시 특정 경로 입력)
2. **Streamlit 앱 실행**  
   `streamlit run app.py`
3. 앱은 인덱스 로딩 후 첫 문제 출제 → 사용자가 응답 → 피드백 → 다음 문제.

## 7. 확장 아이디어
- 난이도 옵션: `베이직(제조사·모델)`, `어드밴스(연식 포함)` 토글.
- 시간 보너스, 리더보드(파일 기반 저장 또는 DB).
- 이미지 썸네일 캐싱으로 로딩 속도 개선 (Pillow).
- 파싱 실패 이미지에 대한 수동 매핑 테이블(`data/manual_overrides.json`) 도입.

## 8. 테스트 전략
- `build_index` 단위 테스트: 샘플 파일명 세트로 make/model/year 파싱 검증.
- `game_logic` 단위 테스트: 오답 중복 방지, 10개 선택지 보장.
- Streamlit: `streamlit run` 로컬 확인, 버튼 인터랙션 수동 테스트.

## 9. 일정 초안
1. 파서 및 인덱스 빌드 스크립트 (0.5d)
2. 게임 로직 구현 및 테스트 (0.5d)
3. Streamlit UI 및 세션 로직 (0.5d)
4. 통합 테스트 & 문서 보완 (0.5d)
