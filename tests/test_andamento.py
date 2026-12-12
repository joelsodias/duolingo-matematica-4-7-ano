from tests.conftest import client, criar_exercicio


# ---------------------------------------------------------------------------
# Task 7: painel de andamento e resultados
# ---------------------------------------------------------------------------


def test_roteador_andamento_registrado_em_api():
    """GET /api/andamento deve existir (antes da implementação retorna 404)."""
    resposta = client.get("/api/andamento")
    assert resposta.status_code == 200


def test_resumo_andamento(db):
    """Verbatim do brief: GET /api/andamento responde 200 com as chaves
    total_exercicios, acertos, erros e porcentagem (aluno padrão "default")."""
    resposta = client.get("/api/andamento")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert "total_exercicios" in dados
    assert "acertos" in dados
    assert "erros" in dados
    assert "porcentagem" in dados


def test_resumo_andamento_reflete_tentativas_registradas(db):
    """O resumo deve refletir as tentativas do aluno padrão, independentemente
    de dados já existentes no banco (delta em relação ao estado anterior).
    total_exercicios conta exercícios distintos (exercicio_id), não o número
    bruto de tentativas."""
    antes = client.get("/api/andamento").json()
    for chave in ("total_exercicios", "acertos", "erros", "porcentagem"):
        assert chave in antes

    ex = criar_exercicio(db, enunciado="Quanto é 2 + 2?", resposta_esperada="4")
    client.post("/api/tentativas", json={"exercicio_id": ex.id, "resposta_aluno": "4"})
    client.post("/api/tentativas", json={"exercicio_id": ex.id, "resposta_aluno": "5"})

    depois = client.get("/api/andamento").json()
    assert depois["total_exercicios"] == antes["total_exercicios"] + 1
    assert depois["acertos"] == antes["acertos"] + 1
    assert depois["erros"] == antes["erros"] + 1
    assert depois["porcentagem"] == round(
        (depois["acertos"] / depois["total_exercicios"]) * 100, 2
    )


def test_resumo_andamento_por_aluno(db):
    ex = criar_exercicio(db, enunciado="Quanto é 2 + 2?", resposta_esperada="4")
    antes = client.get("/api/andamento?aluno_id=turma-a").json()
    client.post(
        "/api/tentativas",
        json={"exercicio_id": ex.id, "resposta_aluno": "4", "aluno_id": "turma-a"},
    )

    resposta = client.get("/api/andamento?aluno_id=turma-a")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["aluno_id"] == "turma-a"
    assert dados["total_exercicios"] == antes["total_exercicios"] + 1
    assert dados["acertos"] == antes["acertos"] + 1
    assert dados["erros"] == antes["erros"]


def test_andamento_por_licao(db):
    ex = criar_exercicio(db, enunciado="Quanto é 2 + 2?", resposta_esperada="4")
    client.post("/api/tentativas", json={"exercicio_id": ex.id, "resposta_aluno": "4"})

    resposta = client.get(f"/api/andamento/licoes/{ex.licao_id}")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["licao_id"] == ex.licao_id
    assert dados["exercicios_feitos"] == 1
    assert dados["acertos"] == 1
    assert dados["concluido"] is True


def test_andamento_licao_sem_tentativas_retorna_zeros(db):
    ex = criar_exercicio(db, enunciado="Quanto é 2 + 2?", resposta_esperada="4")
    resposta = client.get(f"/api/andamento/licoes/{ex.licao_id}")
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["exercicios_feitos"] == 0
    assert dados["acertos"] == 0
    assert dados["erros"] == 0
    assert dados["concluido"] is False


def test_andamento_licao_inexistente_retorna_404():
    resposta = client.get("/api/andamento/licoes/999999")
    assert resposta.status_code == 404
