# AGENTS.md

## Project overview
- `timer/`: self-contained “World Pulse Clock” demo (plain HTML/CSS/JS). Open `timer/index.html` directly or serve the folder with any static server.
- `car_picker/`: Streamlit quiz that identifies car models from images. Main entry point: `car_picker/app.py`.
- `.venv/`: local virtual environment (ignored by git). Recreate it as needed; do not rely on its contents.

## Setup commands
```bash
python -m venv .venv                   # optional but recommended
.\.venv\Scripts\activate               # Windows activation
pip install -r car_picker/requirements.txt
```
Mac/Linux activation: `source .venv/bin/activate`.

## Streamlit quiz workflow
1. Build or refresh the image index (writes `car_picker/data/index.json`):
   ```bash
   python -m car_picker.data.build_index --image-dir <path-to-images>
   ```
   Use the bundled images in `car_picker/` or pass a custom directory. Add `--force` to overwrite an existing index.
2. Launch the app:
   ```bash
   streamlit run car_picker/app.py
   ```
3. Session state keys:
   - `score`: `SessionScore` dataclass tracking totals, streak, and history.
   - `recent`: `deque` that prevents immediate repeats (`engine.recent_buffer` controls length).
   - `question`, `answered`, `selected_index`, `was_correct`: manage the in-progress round.
4. `load_engine()` uses `st.cache_resource`; treat the returned `QuizEngine` as read-only to avoid cross-request mutations.
5. Keep UI text ASCII-friendly so the app renders cleanly on Windows consoles.

## Timer demo workflow
- No build tooling is required. Open `timer/index.html` in a browser or run:
  ```bash
  npx serve timer
  ```
- `timer/script.js` drives city switching, locale tweaks, and animations. Keep dependencies minimal to preserve the instant-load experience.

## Testing and checks
- Lightweight regression check:
  ```bash
  python -m compileall car_picker
  ```
- Clear Streamlit caches between experiments:
  ```bash
  streamlit cache clear
  ```
- Add targeted tests or linting when you touch core logic (e.g., Streamlit `AppTest` scenarios for quiz changes).

## Code style and conventions
- Python: follow existing type hints (`typing`, `pathlib`, dataclasses). Keep functions small and pure where possible; add brief comments only when behavior is non-obvious.
- Front-end: vanilla JS/DOM updates only; avoid adding large frameworks unless absolutely necessary.
- Stick to ASCII in source strings unless you verify broader encoding compatibility.

## Agent tips
- Regenerate the index after adding or removing car images so `QuizEngine` resolves paths correctly.
- When extending scoring or UI metrics, update both `SessionScore` (data) and `app.py` (display) to stay in sync.
- Document new recurring commands here so future agents can reuse them.
