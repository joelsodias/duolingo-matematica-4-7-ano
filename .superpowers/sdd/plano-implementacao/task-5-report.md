# Relatório — Task 5: Submissão de respostas e registro de tentativas

## Status
DONE

## O que foi implementado

Endpoint backend de submissão de respostas do aluno, upload de imagem e histórico de tentativas, conforme o brief da Task 5.

### Arquivos alterados
1. **`src/app/api/endpoints/attempts.py`** — implementou:
   - `POST /api/tentativas` (recebe `{exercicio_id, resposta_aluno, imagem_url?}`, valida resposta contra `resposta_esperada`, salva `Tentativa`, atualiza `Andamento`, retorna `{correto, feedback}`).
   - `GET /api/tentativas` — histórico do aluno (mais recentes primeiro).
   - `POST /api/tentativas/upload` — salva arquivo em `uploads/` e retorna URL.
   - Validação determinística via `_normalizar_resposta()` (caixa, espaços, sinal de menos unicode `→` hífen).
   - Router montado em `/api/attempts` (Task 1) **e** alias `/api/tentativas` (caminho chamado pelo frontend Task 4 / testes Task 5).
2. **`src/app/crud.py`** — `criar_tentativa()`, `atualizar_andamento()` (exercícios_feitos, acertos, concluido quando todos os exercícios da lição respondidos corretamente), `listar_tentativas_por_aluno()`.
3. **`src/app/schemas.py`** — `TentativaResultado` (retorno da submissão, inclui `feedback`).
4. **`src/app/main.py`** — montou router de attempts em `/api/attempts` + alias `/api/tentativas`; montou `/uploads` servindo arquivos estáticos.
5. **`tests/conftest.py`** — fixture `db` e helper `criar_exercicio()` (ano/tópico/lição isolados por chamada para testes determinísticos).
6. **`tests/test_attempts.py`** — testes da Task 5.

### Valores verbatim do brief (atendidos)
- Teste: `client.post("/api/tentativas", json={"exercicio_id": ex.id, "resposta_aluno": "x = -34/15"})` → 200, `correto is True`. ✅
- `Tentativa`: id, exercicio_id FK, aluno_id, resposta_aluno, imagem_url, correto, feedback_ia, explicacao_materia, data. ✅
- `Andamento`: atualiza ao salvar (exercícios_feitos, acertos, concluido). ✅
- Router em `/api/attempts` (Task 1) + `/api/tentativas` para o frontend. ✅
- Upload salva em `uploads/` e retorna URL. ✅

## TDD — RED then GREEN

**RED (antes da implementação):**
- `tests/test_attempts.py` coletou 9 testes; 8 falharam (rota inexistente/404, 405 Method Not Allowed na submissão).
- O teste do brief `test_registrar_tentativa_e_validar` falhava (rota não existia → 404/erro).

**GREEN (após implementação):**
- `pytest tests/test_attempts.py` → 9 passed.
- `pytest tests` (suite completa) → **21 passed** (0 falhas).

## Commits criados
- `d500fd2` — feat: submissão de respostas, upload de imagem e registro de tentativas (6 arquivos, +366/-10 linhas)

## Self-review findings
- Confirmei via servidor real (uvicorn na porta 8001): POST `/api/tentativas` (TestClient 200, `correto is True`), GET `/api/attempts` → 200 (lista de histórico), POST `/api/tentativas/upload` → 200 com URL `/uploads/<uuid>`, GET `/api/tentativas?aluno_id=default` → 200.
- Arquivos `uploads/` criados em testes de smoke estão no `.gitignore` (`uploads/`), não foram commitados.
- Arquivos `data/app.db`, `tests/__pycache__/`, `.superpowers/` são artefatos de runtime/scaffolding, não commitados.
- Aviso do Git (LF → CRLF) é apenas conversão de fim de linha no Windows, sem impacto funcional.

## Issues / concerns
- Nenhum bloqueante. A comparação de resposta é determinística (string normalizada), conforme o brief; a avaliação por IA (Gemini) fica para a Task 6.

## FIX LOOP — Round 1 (correção do achado Critical)

### Achado corrigido
- `src/app/api/endpoints/attempts.py:118` — `POST /api/upload` faltava; a rota existia apenas em `/api/tentativas/upload`. O frontend da Task 4 chama `/api/upload`.

### Mudanças
1. **`src/app/api/endpoints/attempts.py`** — o endpoint `POST /upload` foi movido do router principal de attempts para um router dedicado `upload_router` (apenas o endpoint de upload), evitando duplicar POST/GET `/` sob `/api`.
2. **`src/app/main.py`** — `attempts.upload_router` montado em `/api` (expõe `POST /api/upload`) e em `/api/tentativas` (mantém `POST /api/tentativas/upload` funcionando). O router de attempts não é montado em `/api`.
3. **`src/app/crud.py`** — `Tentativa.correto == True` → `Tentativa.correto.is_(True)` (trivial).
4. **`tests/test_attempts.py`** — adicionado `test_upload_imagem_no_caminho_api_bare` cobrindo `POST /api/upload`.

### Testes
- Comando: `python -m pytest tests/test_attempts.py` → 10 passed (inclui o novo teste de `/api/upload`).
- Comando: `python -m pytest tests` (suite completa) → 22 passed, 0 falhas.

### Report file
C:\dev\opencode\objectives\0007-duolingo-matematica-4-7-ano\.superpowers\sdd\plano-implementacao\task-5-report.md