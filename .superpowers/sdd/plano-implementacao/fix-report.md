# Fix Report — Final Review (5 findings)

Branch: `C:\dev\opencode\objectives\0007-duolingo-matematica-4-7-ano`
Status: all 5 findings fixed, no regressions, tests green.

---

## Finding 1 — "IA indisponível" feedback leaks to student

**Files:** `src/app/api/endpoints/attempts.py`, `src/app/services/llm.py` (no change to llm.py)

**Problem:** `registrar_tentativa` appended `feedback_ia` to the student-facing `feedback` whenever it was truthy. Without `GEMINI_API_KEY`, `avaliar_resolucao` returns the fallback `"IA indisponível: GEMINI_API_KEY não configurada."`, which leaked into every student response ("Resposta correta! IA indisponível...").

**Fix:** The IA diagnosis is appended to the student feedback **only** when the key is configured (`_chave_configurada()`) **and** the returned feedback is not a fallback message (`not startswith("IA indisponível:")`). `feedback_ia` / `explicacao_materia` are still persisted to the `Tentativa` record for the progress panel; only the student-facing `feedback` stays clean (deterministic when no key). Imported `_chave_configurada` from `app.services.llm`.

---

## Finding 2 — `data_conclusao` never filled

**File:** `src/app/crud.py`

**Problem:** `atualizar_andamento` set `andamento.concluido = True` but never wrote `data_conclusao`.

**Fix:** When a lesson becomes concluded and `data_conclusao` is not already set, set `andamento.data_conclusao = datetime.now()` (using `datetime.now`, not the deprecated `utcnow`). Added `from datetime import datetime` to crud.py imports. The original completion date is preserved on subsequent calls (not overwritten).

---

## Finding 3 — `total_exercicios` counts attempts, not unique exercises

**File:** `src/app/api/endpoints/attempts.py` (`resumo_andamento`)

**Problem:** `len(tentativas)` counted every attempt, so one exercise answered 3 times counted 3.

**Fix:** `total_exercicios = len({t.exercicio_id for t in tentativas})` — counts distinct `exercicio_id`. `acertos`/`erros` remain attempt-based (unchanged, per scope).

**Test update:** `tests/test_andamento.py::test_resumo_andamento_reflete_tentativas_registradas` — two attempts on the same exercise now increase `total_exercicios` by `+ 1` (not `+ 2`); docstring updated to describe the distinct-exercise semantics.

---

## Finding 4 — Frontend bypasses upload endpoint, stores base64 in SQLite

**File:** `src/app/static/js/app.js`

**Problem:** `enviarResposta` converted the image to a data URL (base64) and sent it as JSON `imagem_url`, saved straight to `Tentativa.imagem_url`. The dedicated `POST /api/upload` (returns `/uploads/<uuid>`), `uploads/` mount, and `/uploads` route were unused by the UI.

**Fix:**
- Added `uploadImagem(arquivo)` which POSTs `FormData` to `<apiBase>/api/upload` and returns the `url` (`/uploads/<uuid>`).
- `enviarResposta` now calls `uploadImagem` first, stores the returned URL in `corpo.imagem_url`, and no longer embeds base64 in JSON.
- `imagem_url` is returned in the resultado (server and local fallback paths).
- Image is displayed/downloaded: in `mostrarFeedback`, an `<img>` + "Abrir imagem da resolução" link (target `_blank`) is appended to the feedback card when `imagem_url` is present; in the andamento panel (`renderizarPainel`), each tentativa with `imagem_url` gets an "Abrir imagem da resolução" link.

---

## Finding 5 — docker-compose `.env` missing breaks fresh machine

**File:** `src/docker-compose.yml`

**Problem:** `env_file: - .env` where `.env` is gitignored and absent on a fresh clone, so compose failed until the user ran `cp .env.example .env`.

**Fix:** `env_file: [.env.example, .env]` — `.env.example` supplies defaults (placeholder `GEMINI_API_KEY`, IA gracefully off), `.env` overrides. Compose now starts out-of-the-box; the user only replaces the real key. Verified with `docker compose -f src/docker-compose.yml config` (validates; resolves `GEMINI_API_KEY: ""` from the local `.env`, which overrides `.env.example`).

---

## Testing

**Command:** `python -m pytest tests/ -v` (run from project root)

**Result:** `31 passed, 12 warnings in 2.53s` — no regressions. All pre-existing tests pass, including the updated `test_resumo_andamento_reflete_tentativas_registradas`.

Warnings are pre-existing and unrelated to these fixes:
- `google.generativeai` FutureWarning (llm.py:5) — package deprecated, not in scope.
- FastAPI `on_event` DeprecationWarning (main.py:55) — not in scope.
- SQLAlchemy `datetime.utcnow()` DeprecationWarning on the `Tentativa.data` column default — pre-existing, out of scope (Finding 2 only concerns `data_conclusao` in crud.py).

**Docker:** `docker compose -f src/docker-compose.yml config` validates successfully (Docker 28.3.2).

---

## Files changed

1. `src/app/api/endpoints/attempts.py` — Findings 1 & 3 (import `_chave_configurada`; conditional IA feedback append; distinct `exercicio_id` count).
2. `src/app/crud.py` — Finding 2 (`from datetime import datetime`; set `data_conclusao = datetime.now()` on lesson completion).
3. `src/app/static/js/app.js` — Finding 4 (`uploadImagem`; wire `POST /api/upload`; store/return URL; display image in feedback + panel).
4. `src/docker-compose.yml` — Finding 5 (`env_file: [.env.example, .env]`).
5. `tests/test_andamento.py` — Finding 3 test update (`+ 1` distinct exercise; docstring).

Note: `src/requirements.txt` had a pre-existing uncommitted modification (pinned fastapi, added python-multipart) that I did not touch.

---

## Self-review findings

- Completeness: all 5 findings addressed. No new features added beyond Finding 4's required image display/download.
- Discipline: changes are minimal and scoped to the named files/lines. YAGNI respected (did not touch the pre-existing `utcnow` on `Tentativa.data`, did not restructure routers or schemas).
- Quality: names are clear, comments explain the `why`, `datetime.now` replaces the deprecated `utcnow` for the new field, existing test semantics updated to match corrected behavior.
- Verification: 31/31 tests pass; docker-compose config validates.

---

## Issues / concerns

1. **`_smoke_test.py` (scratch, untracked in `.superpowers/sdd/plano-implementacao/`)**: it submits 2 attempts on the **same** exercise and asserts `total_exercicios >= 2`. With Finding 3's distinct-exercise semantics that value is now `1`, so that smoke assertion no longer holds. It is not part of `pytest tests/` and requires a running container; I left it untouched. If it is run against the fixed code, update it to submit on two distinct exercises (or relax to `>= 1`).
2. **Finding 1 detection of "fallback"**: I detect fallback messages by the `IA indisponível:` prefix, matching all three fallback branches in `avaliar_resolucao` (no key, call exception, empty response). A future IA response that legitimately begins with that prefix would be suppressed — acceptable given the current contract.
3. Pre-existing deprecation warnings (`utcnow` on `Tentativa.data`, FastAPI `on_event`, `google.generativeai`) remain out of scope per the "only these 5 fixes" instruction.
