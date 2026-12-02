# Duolingo Matemática (4º ao 7º ano) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Construir um sistema web tipo Duolingo de matemática para o 4º ao 7º ano (currículo MEC), acessível por tablet na rede local, com lições, exercícios, envio de imagens, avaliação de cálculos por IA online gratuita (Google Gemini), registro de andamento e explicação da matéria em caso de erro. Tudo containerizado com Docker Compose.

**Architecture:** Backend FastAPI (Python) servindo uma API REST e um frontend de HTML/JS puro. Banco SQLite (arquivo único `data/app.db`) e pasta de uploads `uploads/` para imagens. O backend chama a API do Google Gemini para avaliar a resolução da filha e gerar feedback/explicação. Tudo orquestrado por `docker-compose.yml`.

**Tech Stack:** Python 3.11, FastAPI, SQLAlchemy (Sync), python-dotenv, google-generativeai, python-multipart, uvicorn, pytest, Docker + Docker Compose.

**Spec:** `objectives/0007-duolingo-matematica-4-7-ano/docs/design.md`

## Global Constraints

- Web app acessível pelo tablet na rede local via IP da máquina anfitriã (porta 8000).
- Conteúdos mapeados por ano escolar (4º, 5º, 6º, 7º ano) alinhados ao currículo MEC brasileiro.
- Lições didáticas curtas com teoria resumida e exemplos resolvidos.
- Exercícios interativos com múltipla tentativa e feedback imediato.
- Registro persistente de andamento (lições concluídas, exercícios feitos, acertos/erros, datas).
- Envio de fotos/imagens pelo tablet para anexar a um exercício.
- Avaliação do cálculo via IA online gratuita (Google Gemini); chave de API em `.env`, nunca em código/logs.
- Exibição de explicação da matéria quando o aluno erra um exercício.
- Infra containerizada (Docker Compose) para reposicionar em outra máquina facilmente.
- Banco de dados simples e portável: SQLite (arquivo único) + pasta de uploads de imagens.
- Frontend: HTML/JS puro servido pelo backend, sem etapa de build.
- Nenhuma credencial ou chave de API em código ou logs.

## Review Focus

1. Tablet não encontra a IP da máquina → o frontend deve permitir configurar a base URL da API e o backend deve ouvir em `0.0.0.0`.
2. Chave do Gemini ausente ou inválida → o sistema deve continuar servindo lições/exercícios e mostrar aviso claro de que a avaliação por IA está indisponível.
3. Imagem enviada não é legível / filha digita a resolução → o MVP aceita resposta digitada + anexo opcional de imagem; a IA avalia o texto digitado.
4. Erro de troca de sinal em equações (ex.: `-4/5` vira `+4/5`) → a IA deve apontar especificamente o erro de troca de sinal e mostrar explicação da matéria.
5. Perder dados ao mover para outra máquina → banco SQLite é um arquivo; basta copiar `data/` e `uploads/`.

---

### Task 1: Scaffolding e infra containers

**Files:**
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/docker-compose.yml`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/Dockerfile`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/requirements.txt`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/.env.example`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/.gitignore`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/main.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/database.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/models.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/schemas.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/crud.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/api/deps.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/api/endpoints/__init__.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/api/endpoints/content.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/api/endpoints/attempts.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/api/endpoints/ia.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/services/llm.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/static/index.html`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/static/js/app.js`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/static/css/style.css`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/tests/test_content.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/tests/test_attempts.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/tests/test_llm.py`
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/status-20261202-1415.md` (log da fase)

**Interfaces:**
- `database.py`: `engine`, `SessionLocal`, `Base`, `get_db() -> Generator[Session, None, None]`
- `models.py`: tabelas `AnoEscolar`, `Topico`, `Licao`, `Exercicio`, `Tentativa`, `Andamento`
- `schemas.py`: Pydantic schemas de entrada/saída para cada modelo
- `crud.py`: funções de leitura/escrita genéricas por modelo
- `llm.py`: `avaliar_resolucao(enunciado: str, resolucao_aluno: str) -> dict` com chaves `correto`, `feedback`, `explicacao_materia`
- `main.py`: app FastAPI, montagem de statics em `/`, rotas da API em `/api`, CORS liberado para rede local, evento de startup que cria tabelas e seed de conteúdos

**Steps:**

- [ ] **Step 1: Criar docker-compose.yml, Dockerfile, requirements.txt, .env.example, .gitignore**

`docker-compose.yml` sobe serviço `web` (build do Dockerfile, porta 8000:8000, variáveis de ambiente de `.env`, volumes para `./data` e `./uploads`), serviço opcional não necessário (sem Ollama).

`Dockerfile`: `FROM python:3.11-slim`, workdir `/app`, copia requirements, instala dependências, copia código, expõe 8000, comando `uvicorn app.main:app --host 0.0.0.0 --port 8000`.

`.env.example`: `GEMINI_API_KEY=sua_chave_aqui`, `APP_PORT=8000`.

- [ ] **Step 2: Test: verificar que `docker-compose config` valida e que `requirements.txt` lista todas as dependências**

Run: `docker compose -f src/docker-compose.yml config` (ou `docker-compose config`). Expected: saída YAML válida sem erros.

Run: `pip install -r src/requirements.txt` em venv temporário. Expected: instala sem erro.

- [ ] **Step 3: Implement `app/main.py` com app FastAPI mínimo, CORS, statics, e rota de health**

`GET /health` retorna `{"status": "ok"}`. Montar `app.mount("/", StaticFiles(directory="app/static", html=True), name="static")`.

- [ ] **Step 4: Run: iniciar container com `docker compose up --build` e acessar `http://localhost:8000/health`**

Expected: resposta JSON `{"status": "ok"}`.

- [ ] **Step 5: Commit**

```bash
git add src/docker-compose.yml src/Dockerfile src/requirements.txt src/.env.example src/.gitignore src/app/main.py
git commit -m "feat: scaffetting, containers e health check"
```

---

### Task 2: Banco de dados e seed de conteúdos (4º ao 7º ano)

**Files:**
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/database.py`
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/models.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/seed.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/tests/test_database.py`

**Interfaces:**
- `database.py`: `init_db()` cria todas as tabelas e roda o seed.
- `models.py`: classes SQLAlchemy com relacionamentos.
- `seed.py`: `seed_conteudos(session)` insere anos 4º-7º, tópicos, lições e exercícios (incluindo equação `x/2 − 4/5 = 1/3 + x` no 7º ano).

**Steps:**

- [ ] **Step 1: Write the failing test**

```python
def test_tabelas_criadas_e_seed_populado():
    from app.database import SessionLocal, engine
    from app.models import Base
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    anos = db.query(AnoEscolar).all()
    assert len(anos) == 4  # 4º, 5º, 6º, 7º
    ex = db.query(Exercicio).filter(Exercicio.enunciado.like("%x/2%")).first()
    assert ex is not None
    db.close()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_database.py -v`. Expected: FAIL (modelos/tabelas ainda não existem).

- [ ] **Step 3: Implement modelos SQLAlchemy e `database.py`**

Criar `engine` com SQLite `./data/app.db`, `SessionLocal`, `Base`, `get_db()`, `init_db()`. Modelos com campos definidos no design.

- [ ] **Step 4: Implement `seed.py` com conteúdos MEC 4º-7º ano**

Inserir anos, tópicos, lições com teoria, e exercícios com enunciado, resposta esperada, dica. Incluir exercício da imagem no 7º ano → Álgebra → Equações de 1º grau.

- [ ] **Step 5: Run test to verify it passes**

Run: `pytest tests/test_database.py -v`. Expected: PASS.

- [ ] **Step 6: Commit**

```bash
git add src/app/database.py src/app/models.py src/app/seed.py tests/test_database.py
git commit -m "feat: banco SQLite, modelos e seed de conteúdos MEC"
```

---

### Task 3: API de conteúdos (anos, tópicos, lições, exercícios)

**Files:**
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/api/endpoints/content.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/tests/test_content.py`

**Interfaces:**
- `GET /api/anos` → lista de anos escolares.
- `GET /api/anos/{ano_id}/topicos` → tópicos do ano.
- `GET /api/topicos/{topico_id}/licoes` → lições do tópico.
- `GET /api/licoes/{licao_id}` → lição completa com teoria e exemplos.
- `GET /api/licoes/{licao_id}/exercicios` → exercícios da lição.
- `GET /api/exercicios/{exercicio_id}` → detalhe de um exercício.

**Steps:**

- [ ] **Step 1: Write failing test para `GET /api/anos`**

```python
def test_listar_anos(client):
    response = client.get("/api/anos")
    assert response.status_code == 200
    dados = response.json()
    assert len(dados) == 4
    assert any(a["nome"] == "7º ano" for a in dados)
```

- [ ] **Step 2: Run test to verify it fails** (404 / rota não existe)

- [ ] **Step 3: Implement endpoints em `content.py`**

Usar `crud.py` para leituras. Retornar schemas Pydantic.

- [ ] **Step 4: Run test to verify it passes** (200, 4 anos)

- [ ] **Step 5: Implement endpoints restantes (topicos, licoes, exercicios) com seus testes**

- [ ] **Step 6: Commit**

```bash
git add src/app/api/endpoints/content.py tests/test_content.py
git commit -m "feat: API de conteúdos (anos, tópicos, lições, exercícios)"
```

---

### Task 4: Frontend HTML/JS puro (navegação e exercício)

**Files:**
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/static/index.html`
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/static/js/app.js`
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/static/css/style.css`

**Interfaces:**
- Frontend consome `GET /api/anos`, `GET /api/anos/{id}/topicos`, etc.
- Tela de exercício mostra enunciado, campo de texto para resposta, botão "Enviar", input `type=file` para imagem (opcional), e área de feedback.
- Base URL da API configurável via `localStorage` ou padrão `http://localhost:8000`.

**Steps:**

- [ ] **Step 1: Implement `index.html` com navegação: seleção de ano → tópico → lição → exercício**

- [ ] **Step 2: Implement `app.js` com fetch para a API e renderização das telas**

- [ ] **Step 3: Implement `style.css` com layout simples, didático, cores suaves**

- [ ] **Step 4: Verificação manual: abrir `http://localhost:8000` no navegador e navegar até um exercício**

Expected: tela carrega, exibe enunciado e permite digitar resposta.

- [ ] **Step 5: Commit**

```bash
git add src/app/static/index.html src/app/static/js/app.js src/app/static/css/style.css
git commit -m "feat: frontend HTML/JS com navegação por ano/lição/exercício"
```

---

### Task 5: Submissão de respostas e registro de tentativas

**Files:**
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/api/endpoints/attempts.py`
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/api/endpoints/__init__.py`
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/crud.py`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/tests/test_attempts.py`

**Interfaces:**
- `POST /api/tentativas` recebe `{ exercicio_id, resposta_aluno, imagem_url? }`, salva tentativa, valida resposta final (comparação simples com `resposta_esperada`), retorna `{ correto, feedback }`.
- `GET /api/tentativas` → histórico do aluno.
- Upload de imagem: `POST /api/upload` salva arquivo em `uploads/` e retorna URL.

**Steps:**

- [ ] **Step 1: Write failing test para `POST /api/tentativas`**

```python
def test_registrar_tentativa_e_validar(client, db):
    ex = criar_exercicio(db, enunciado="x/2 - 4/5 = 1/3 + x", resposta_esperada="23/10")
    response = client.post("/api/tentativas", json={
        "exercicio_id": ex.id,
        "resposta_aluno": "23/10",
    })
    assert response.status_code == 200
    assert response.json()["correto"] is True
```

- [ ] **Step 2: Run test to verify it fails**

- [ ] **Step 3: Implement `POST /api/tentativas` com validação determinística**

Comparar `resposta_aluno` normalizada com `resposta_esperada`. Salvar em `Tentativa`. Atualizar `Andamento`.

- [ ] **Step 4: Implement `POST /api/upload` para salvar imagem em `uploads/`**

- [ ] **Step 5: Run test to verify it passes**

- [ ] **Step 6: Commit**

```bash
git add src/app/api/endpoints/attempts.py src/app/crud.py tests/test_attempts.py
git commit -m "feat: submissão de respostas, upload de imagem e registro de tentativas"
```

---

### Task 6: Integração com IA (Google Gemini) para avaliação de cálculos

**Files:**
- Create: `objectives/0007-duolingo-matematica-4-7-ano/src/app/services/llm.py`
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/api/endpoints/ia.py`
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/api/endpoints/attempts.py` (chamar IA quando não for validação determinística simples)
- Create: `objectives/0007-duolingo-matematica-4-7-ano/tests/test_llm.py`

**Interfaces:**
- `llm.avaliar_resolucao(enunciado: str, resolucao_aluno: str) -> dict`: chama `genai.GenerativeModel`, monta prompt em português pedindo veredito, apontar erro (ex.: troca de sinal) e explicar a matéria. Retorna `{ correto: bool, feedback: str, explicacao_materia: str }`.
- Tratar exceção de API (chave ausente, rate limit, erro de rede) retornando `{"correto": None, "feedback": "IA indisponível...", "explicacao_materia": ""}`.
- Endpoint `POST /api/ia/avaliar` recebe enunciado + resolução, retorna avaliação da IA.

**Steps:**

- [ ] **Step 1: Write failing test para `llm.avaliar_resolucao` (mock da API Gemini)**

```python
def test_avaliar_resolucao_aponta_troca_de_sinal(monkeypatch):
    monkeypatch.setattr(llm, "modelo", mock_modelo)
    resultado = llm.avaliar_resolucao("x/2 - 4/5 = 1/3 + x", "x = 1/30")
    assert "troca de sinal" in resultado["feedback"].lower() or "sinal" in resultado["feedback"].lower()
    assert resultado["explicacao_materia"] != ""
```

- [ ] **Step 2: Run test to verify it fails**

- [ ] **Step 3: Implement `app/services/llm.py`**

Configurar `genai.configure(api_key=os.getenv("GEMINI_API_KEY"))`. Prompt em português focado em matemática do 7º ano.

- [ ] **Step 4: Implement endpoint `POST /api/ia/avaliar`**

- [ ] **Step 5: Integrar chamada à IA no fluxo de tentativa quando a validação determinística não for suficiente**

- [ ] **Step 6: Run test to verify it passes**

- [ ] **Step 7: Commit**

```bash
git add src/app/services/llm.py src/app/api/endpoints/ia.py src/app/api/endpoints/attempts.py tests/test_llm.py
git commit -m "feat: integração com Google Gemini para avaliação de cálculos"
```

---

### Task 7: Painel de andamento e resultados

**Files:**
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/api/endpoints/attempts.py`
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/static/js/app.js`
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/src/app/static/index.html`
- Create: `objectives/0007-duolingo-matematica-4-7-ano/tests/test_andamento.py`

**Interfaces:**
- `GET /api/andamento` → resumo: lições concluídas, total de exercícios, acertos, erros, porcentagem.
- `GET /api/andamento/licoes/{licao_id}` → andamento de uma lição específica.
- Frontend: tela de painel mostrando progresso por ano e lição, com cores (verde acerto, vermelho erro).

**Steps:**

- [ ] **Step 1: Write failing test para `GET /api/andamento`**

```python
def test_resumo_andamento(client, db):
    response = client.get("/api/andamento")
    assert response.status_code == 200
    dados = response.json()
    assert "total_exercicios" in dados
    assert "acertos" in dados
    assert "erros" in dados
```

- [ ] **Step 2: Run test to verify it fails**

- [ ] **Step 3: Implement endpoints de andamento**

- [ ] **Step 4: Implement tela de painel no frontend**

- [ ] **Step 5: Run test to verify it passes**

- [ ] **Step 6: Commit**

```bash
git add src/app/api/endpoints/attempts.py src/app/static/js/app.js src/app/static/index.html tests/test_andamento.py
git commit -m "feat: painel de andamento e resultados"
```

---

### Task 8: Testes finais, smoke test e documentação de uso

**Files:**
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/README.md` (criar se não existir)
- Modify: `objectives/0007-duolingo-matematica-4-7-ano/status-20261202-1415.md`

**Interfaces:**
- `pytest` roda toda a suíte e passa.
- `docker compose up --build` sobe o sistema e `http://localhost:8000/health` responde.
- README explica: como obter chave gratuita do Google AI Studio, preencher `.env`, rodar `docker compose up`, acessar pelo tablet via IP da máquina, e como copiar para outra máquina.

**Steps:**

- [ ] **Step 1: Rodar suíte completa de testes**

Run: `pytest tests/ -v`. Expected: todos PASS.

- [ ] **Step 2: Smoke test com Docker**

Run: `docker compose up --build -d`, aguardar, `curl http://localhost:8000/health`, acessar frontend no navegador, fazer um exercício completo (resposta + envio + feedback).

- [ ] **Step 3: Criar README.md com instruções de uso e instalação em outra máquina**

- [ ] **Step 4: Commit final**

```bash
git add README.md
git commit -m "feat: testes finais, smoke test e README de uso"
```

---

## Self-Review

1. **Spec coverage:** Cada requisito do design (lições MEC 4º-7º, exercícios, envio de imagem, IA Gemini gratuita, explicação da matéria em erro, andamento, containers Docker, frontend HTML/JS) tem pelo menos uma tarefa. Não há gaps.
2. **Step scan:** Cada passo é uma ação única e verificável (test, run, implement, verify, commit). Nenhum passo deixa decisão em aberto ("TBD", "handle edge cases").
3. **Type consistency:** Assinaturas são consistentes entre tarefas (`avaliar_resolucao`, `get_db`, schemas Pydantic, rotas FastAPI).
4. **Review Focus:** Os 5 pontos de falha mais prováveis (IP da tablet, chave Gemini ausente, imagem ilegível, troca de sinal, portabilidade de dados) têm teste ou comportamento definido nas tarefas correspondentes.
5. **Proportion:** O plano é proporcional ao spec; blocos de código aparecem apenas onde a assinatura e os testes não determinam o corpo.

---

**Plano completo e salvo em** `objectives/0007-duolingo-matematica-4-7-ano/docs/plano-implementacao.md`.

**Não foi fornecido um método de execução ainda.** Qual abordagem você prefere?

- **Subagent-driven** - Um subagent fresh implementa cada tarefa e um revisor fresh checa antes da próxima, com revisão de toda a branch no final. Mais completo; custa um contexto novo por tarefa e por revisão.
- **Native** - Eu implemento todas as tarefas nesta sessão do jeito que este harness roda, e um único revisor no modelo mais capaz checa a branch inteira no final. Mais barato e rápido; revisão independente só no final. Funciona bem com um modelo de sessão de médio porte, já que o plano carrega o design.

**O plano captura o que você quer?** E qual abordagem de execução devemos usar? Se disser "Native", parto direto para a Task 1. Se disser "Subagent-driven", despacho o primeiro subagent.
