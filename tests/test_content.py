from tests.conftest import client


def test_health_retorna_ok():
    resposta = client.get("/health")
    assert resposta.status_code == 200
    assert resposta.json() == {"status": "ok"}


def test_roteador_conteudo_registrado_em_api():
    resposta = client.get("/api/content/")
    assert resposta.status_code == 200
    assert "mensagem" in resposta.json()


def test_frontend_esta_montado_em_raiz():
    resposta = client.get("/")
    assert resposta.status_code == 200
    assert "text/html" in resposta.headers.get("content-type", "")


# ---------------------------------------------------------------------------
# Task 3: API de conteúdos (anos, tópicos, lições, exercícios)
#
# Os caminhos da API são montados sob o prefixo /api/content (definido em
# app/main.py, Task 1). O brief expressa os caminhos relativos a esse prefixo
# (ex.: /api/anos); os testes usam o caminho completo (/api/content/anos).
# Os valores de afirmação (4 anos, "7º ano", equação x/2 − 4/5 = 1/3 + x)
# são do brief, verbatim.
# ---------------------------------------------------------------------------

def test_listar_anos():
    response = client.get("/api/content/anos")
    assert response.status_code == 200
    dados = response.json()
    assert len(dados) == 4
    assert any(a["nome"] == "7º ano" for a in dados)


def _ano_7o():
    dados = client.get("/api/content/anos").json()
    return next(a for a in dados if a["nome"] == "7º ano")


def test_listar_topicos_do_ano():
    ano_7 = _ano_7o()
    resposta = client.get(f"/api/content/anos/{ano_7['id']}/topicos")
    assert resposta.status_code == 200
    topicos = resposta.json()
    assert len(topicos) >= 1
    assert all(t["ano_id"] == ano_7["id"] for t in topicos)
    assert any(t["nome"] == "Álgebra" for t in topicos)


def test_listar_licoes_do_topico():
    ano_7 = _ano_7o()
    topicos = client.get(f"/api/content/anos/{ano_7['id']}/topicos").json()
    topico = next(t for t in topicos if t["nome"] == "Álgebra")
    resposta = client.get(f"/api/content/topicos/{topico['id']}/licoes")
    assert resposta.status_code == 200
    licoes = resposta.json()
    assert len(licoes) >= 1
    assert all(l["topico_id"] == topico["id"] for l in licoes)
    assert any(l["titulo"] == "Equações de 1º grau" for l in licoes)


def test_obter_licao_com_teoria_e_exemplos():
    ano_7 = _ano_7o()
    topicos = client.get(f"/api/content/anos/{ano_7['id']}/topicos").json()
    topico = next(t for t in topicos if t["nome"] == "Álgebra")
    licoes = client.get(f"/api/content/topicos/{topico['id']}/licoes").json()
    licao = next(l for l in licoes if l["titulo"] == "Equações de 1º grau")
    resposta = client.get(f"/api/content/licoes/{licao['id']}")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["id"] == licao["id"]
    assert dados["titulo"] == "Equações de 1º grau"
    assert "x/2 − 4/5 = 1/3 + x" in (dados.get("conteudo_teoria") or "")
    assert dados.get("exemplos_resolvidos")


def test_listar_exercicios_da_licao():
    ano_7 = _ano_7o()
    topicos = client.get(f"/api/content/anos/{ano_7['id']}/topicos").json()
    topico = next(t for t in topicos if t["nome"] == "Álgebra")
    licoes = client.get(f"/api/content/topicos/{topico['id']}/licoes").json()
    licao = next(l for l in licoes if l["titulo"] == "Equações de 1º grau")
    resposta = client.get(f"/api/content/licoes/{licao['id']}/exercicios")
    assert resposta.status_code == 200
    exercicios = resposta.json()
    assert len(exercicios) >= 1
    assert all(e["licao_id"] == licao["id"] for e in exercicios)
    assert any("x/2" in (e.get("enunciado") or "") for e in exercicios)


def test_obter_exercicio_detalhe():
    ano_7 = _ano_7o()
    topicos = client.get(f"/api/content/anos/{ano_7['id']}/topicos").json()
    topico = next(t for t in topicos if t["nome"] == "Álgebra")
    licoes = client.get(f"/api/content/topicos/{topico['id']}/licoes").json()
    licao = next(l for l in licoes if l["titulo"] == "Equações de 1º grau")
    exercicios = client.get(f"/api/content/licoes/{licao['id']}/exercicios").json()
    exercicio = next(e for e in exercicios if "x/2" in (e.get("enunciado") or ""))
    resposta = client.get(f"/api/content/exercicios/{exercicio['id']}")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["id"] == exercicio["id"]
    assert "x/2 − 4/5 = 1/3 + x" in dados["enunciado"]
    assert dados["tipo"] == "multipla_escolha"
    assert isinstance(dados["ordem"], int)
