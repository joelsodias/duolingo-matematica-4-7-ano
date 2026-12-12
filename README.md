# Duolingo Matemática — 4º ao 7º ano

Sistema web tipo Duolingo de matemática para os anos iniciais do ensino fundamental (4º, 5º, 6º e 7º ano), com conteúdos alinhados ao currículo MEC brasileiro. Acesso pela rede local (tablet via IP da máquina anfitriã, porta 8000), infraestrutura containerizada com Docker Compose e banco de dados SQLite portável (arquivo único + pasta de uploads de imagens).

---

## Índice
1. [Sobre o projeto](#sobre-o-projeto)
2. [Pré-requisitos](#pré-requisitos)
3. [Passo 1 — Obter chave gratuita do Google AI Studio](#passo-1--obter-chave-gratuita-do-google-ai-studio)
4. [Passo 2 — Configurar o `.env` (fora do repositório)](#passo-2--configurar-o-env-fora-do-repositório)
5. [Passo 3 — Rodar o sistema (`docker compose up`)](#passo-3--rodar-o-sistema-docker-compose-up)
6. [Passo 4 — Acessar pelo tablet na rede local](#passo-4--acessar-pelo-tablet-na-rede-local)
7. [Usar o sistema (navegação e exercícios)](#usar-o-sistema-navegação-e-exercícios)
8. [Copiar para outra máquina](#copiar-para-outra-máquina)
9. [Execução dos testes automatizados](#execução-dos-testes-automatizados)
10. [Arquitetura e restrições](#arquitetura-e-restrições)

---

## Sobre o projeto

- **Stack:** Python 3.11, FastAPI, SQLAlchemy (sync), SQLite, python-dotenv, google-generativeai (Google Gemini), Uvicorn, pytest.
- **Frontend:** HTML/JS puro servido pelo próprio FastAPI, sem etapa de build.
- **Banco de dados:** SQLite (arquivo único `data/app.db`) + pasta `uploads/` para imagens das resoluções dos alunos.
- **IA:** avaliação opcional via Google Gemini (camada gratuita do Google AI Studio). A chave fica apenas no `.env`, nunca no código nem nos logs. Sem chave, o sistema continua funcionando com validação determinística e aviso de "IA indisponível".
- **Conteúdos:** mapeados por ano escolar (4º ao 7º ano) alinhados ao currículo MEC, incluindo a equação de 1º grau `x/2 − 4/5 = 1/3 + x` do 7º ano.

---

## Pré-requisitos

- [Docker](https://www.docker.com/) e [Docker Compose](https://docs.docker.com/compose/) instalados na máquina anfitriã.
- A porta **8000** deve estar livre na máquina.

---

## Passo 1 — Obter chave gratuita do Google AI Studio

A IA (Google Gemini) usa a camada gratuita do Google AI Studio:

1. Acesse [https://aistudio.google.com/](https://aistudio.google.com/) (Google AI Studio).
2. Faça login com sua conta Google.
3. Em "Obter chave de API" (Get API key), crie uma nova chave.
4. Copie a chave gerada.

> A chave é usada apenas para o enriquecimento de feedback com a IA. O sistema funciona sem ela (validação determinística + aviso de IA indisponível).

---

## Passo 2 — Configurar o `.env` (fora do repositório)

Nunca commite credenciais. O arquivo `.env` fica **fora do repositório** (já está ignorado pelo `.gitignore` e pelo `.dockerignore`).

Na pasta `src/`, crie o arquivo `.env` a partir do exemplo:

```bash
cp .env.example .env
```

Edite o `.env` preenchendo a chave obtida no Passo 1:

```env
# Chave gratuita do Google AI Studio (fora do repositório).
# Sem chave, o app continua servindo lições/exercícios com aviso de IA indisponível.
GEMINI_API_KEY=SUA_CHAVE_AQUI

APP_PORT=8000
```

- Substitua `SUA_CHAVE_AQUI` pela chave copiada do AI Studio.
- Não informe a chave em código-fonte nem em logs.

---

## Passo 3 — Rodar o sistema (`docker compose up`)

Na pasta `src/`, suba o container:

```bash
docker compose up --build
```

Ou, em segundo plano:

```bash
docker compose up --build -d
```

O backend fica exposto na porta **8000**. Verifique o endpoint de saúde:

```bash
curl http://localhost:8000/health
# resposta esperada: {"status":"ok"}
```

O frontend (HTML/JS puro) é servido na raiz: `http://localhost:8000/`. A documentação interativa da API fica em `http://localhost:8000/docs`.

Para derrubar:

```bash
docker compose down
```

---

## Passo 4 — Acessar pelo tablet na rede local

O app é acessível por qualquer dispositivo na mesma rede local via IP da máquina anfitriã, porta 8000:

```
http://<IP-DA-MÁQUINA-ANFITRIÃ>:8000
```

Exemplo: se o IP da máquina for `192.168.1.15`, acesse no tablet:

```
http://192.168.1.15:8000
```

- O CORS está liberado para a rede local (`allow_origins=["*"]`).
- No frontend, o campo "API:" permite ajustar a base URL (p. ex. `http://192.168.1.15:8000`) caso o tablet não resolva `localhost`.

---

## Usar o sistema (navegação e exercícios)

Fluxo do aluno (sem etapa de build):

1. **Escolha o ano escolar** (4º, 5º, 6º ou 7º ano).
2. **Escolha o tópico** dentro do ano.
3. **Escolha a lição** (teoria + exemplos resolvidos).
4. **Escolha o exercício** e digite a resposta (pode anexar imagem da resolução, opcional).
5. **Envie** a resposta: validação determinística contra a resposta esperada e, quando a chave do Gemini estiver configurada, feedback e explicação da matéria pela IA.
6. **Verifique o painel de andamento** (botão "Painel de andamento"): lições concluídas, exercícios respondidos, acertos, erros, aproveitamento e progresso por ano/tópico/lição.

---

## Copiar para outra máquina

O sistema foi projetado para ser reposicionado facilmente. Leve para a outra máquina:

1. A pasta `src/` do projeto (ou o repositório clonado).
2. O arquivo `.env` com a `GEMINI_API_KEY` (**fora do repositório**, não commite).
3. O banco de dados: o SQLite é um único arquivo (`src/data/app.db`). Copie a pasta `data/` junto para preservar conteúdos, tentativas e andamento.
4. A pasta de uploads de imagens: `src/uploads/`.

Na outra máquina:

```bash
cd src
docker compose up --build
```

Acesse por `http://localhost:8000` ou pelo IP da máquina na rede local. Como o banco é um único arquivo SQLite e as imagens ficam na pasta `uploads/`, a migração é apenas copiar esses dois diretórios mais o `.env`.

---

## Execução dos testes automatizados

Na raiz do projeto (fora do container, com Python instalado):

```bash
pytest tests/ -v
```

Esperado: **31+ testes passando**, cobrindo health, API de conteúdos (anos → tópicos → lições → exercícios), submissão de tentativas, validação determinística, upload de imagem, painel de andamento e integração com a IA (com fallback sem chave).

---

## Arquitetura e restrições

| Restrição | Como é atendida |
|---|---|
| Tablet na rede local via IP, porta 8000 | FastAPI escuta em `0.0.0.0:8000`; CORS liberado |
| Conteúdos por ano (4º–7º), currículo MEC | Seed `app/seed.py` com 4 anos, tópicos, lições e exercícios MEC |
| Infra containerizada, fácil de reposicionar | `Dockerfile` + `docker-compose.yml` com volumes `data/` e `uploads/` |
| Banco simples e portável | SQLite arquivo único + pasta `uploads/` |
| Sem credenciais no código/logs | `GEMINI_API_KEY` apenas no `.env` (ignorado pelo git/docker) |
| Frontend HTML/JS puro, sem build | `app/static/` servido pelo FastAPI, sem etapa de build |
| IA gratuita online | Google Gemini (Google AI Studio), chave no `.env` |

---

**Arquivos principais:** `src/app/main.py` (app, `/health`, rotas, seed no startup), `src/app/database.py` (SQLite), `src/app/seed.py` (conteúdos MEC), `src/app/api/endpoints/` (conteúdo, tentativas/upload, IA, andamento), `src/app/static/` (frontend HTML/JS), `tests/` (suite automatizada).
