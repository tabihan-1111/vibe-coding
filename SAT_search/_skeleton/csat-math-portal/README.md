# CSAT Math Portal (Skeleton)

한국 **대학수학능력시험(수능) 수학** 관련 자료를 **안내 웹사이트(마크다운 기반)**와 **Gradio 챗봇**으로 제공하기 위한 *오픈 스켈레톤*입니다.
> ⚠️ **법적/저작권**: 이 스켈레톤은 **원문(문항/해설 PDF)**를 저장/배포하지 않습니다. 실제 운영 시 **공식 출처(평가원/EBS 등) 링크**만 공개 사이트에 노출하고, 사본/추출물은 **비공개 스토리지**에 보관하세요.

## 구성
- `docs/` — MkDocs 사이트 문서 (Markdown).
- `content/` — 잘게 나눈(“슬라이스”) 마크다운 DB. **원문 텍스트가 아닌 메타/요약/원리 중심**.
- `src/` — 수집/보관/슬라이싱/색인/검색 코드.
- `app/` — Gradio 기반 챗봇/검색 UI.
- `data/` — (비공개) PDF 원본(사본) 보관소, 인덱스, 임시 산출물.
- `.github/workflows/build-site.yml` — MkDocs로 GitHub Pages 배포 예시.

## 빠른 시작
```bash
# 1) (선택) 가상환경
python -m venv .venv && source .venv/bin/activate

# 2) 설치 (코어만)
pip install -r requirements-core.txt

# 3) 문서 사이트 미리보기
mkdocs serve

# 4) 간단 검색/챗봇 데모
pip install -r requirements-min-demo.txt
python app/gradio/main.py
```

## 요구 사항(권장)
- Python 3.10+
- (검색 고도화) `sentence-transformers`, `faiss-cpu`
- (PDF/이미지) `pymupdf`, `pdfminer.six`, `easyocr`

## 라이선스
- **코드**: MIT
- **문서(예시)**: CC-BY-4.0
- **주의**: 수능 문제 원문/해설 PDF 등 제3자 저작물은 **저작권 보호 대상**입니다. 링크만 공개하세요.
