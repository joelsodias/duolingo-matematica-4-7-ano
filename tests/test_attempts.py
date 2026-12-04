from tests.conftest import client, criar_exercicio


def test_roteador_tentativas_registrado_em_api():
    resposta = client.get("/api/attempts")
    assert resposta.status_code == 200
    assert isinstance(resposta.json(), list)


def test_cors_permitido_em_rotas_api():
    resposta = client.get(
        "/api/attempts", headers={"Origin": "http://localhost:8000"}
    )
    assert resposta.status_code == 200
    assert (
        resposta.headers.get("access-control-allow-origin") == "*"
        or resposta.headers.get("access-control-allow-origin") == "http://localhost:8000"
    )


def test_registrar_tentativa_e_validar(db):
    ex = criar_exercicio(db, enunciado="x/2 - 4/5 = 1/3 + x", resposta_esperada="x = -34/15")
    response = client.post("/api/tentativas", json={
        "exercicio_id": ex.id,
        "resposta_aluno": "x = -34/15",
    })
    assert response.status_code == 200
    assert response.json()["correto"] is True


def test_registrar_tentativa_resposta_errada(db):
    ex = criar_exercicio(db, enunciado="Quanto é 2 + 2?", resposta_esperada="4")
    response = client.post("/api/tentativas", json={
        "exercicio_id": ex.id,
        "resposta_aluno": "5",
    })
    assert response.status_code == 200
    assert response.json()["correto"] is False


def test_registrar_tentativa_normaliza_espacos_e_caixa(db):
    ex = criar_exercicio(db, enunciado="Quanto é 2 + 2?", resposta_esperada="4")
    response = client.post("/api/tentativas", json={
        "exercicio_id": ex.id,
        "resposta_aluno": "  4 ",
    })
    assert response.status_code == 200
    assert response.json()["correto"] is True


def test_registrar_tentativa_exercicio_inexistente_retorna_404(db):
    response = client.post("/api/tentativas", json={
        "exercicio_id": 999999,
        "resposta_aluno": "4",
    })
    assert response.status_code == 404


def test_registrar_tentativa_atualiza_andamento(db):
    ex = criar_exercicio(db, enunciado="Quanto é 2 + 2?", resposta_esperada="4")
    client.post("/api/tentativas", json={"exercicio_id": ex.id, "resposta_aluno": "4"})

    from app.models import Andamento

    andamento = (
        db.query(Andamento)
        .filter_by(aluno_id="default", licao_id=ex.licao_id)
        .first()
    )
    assert andamento is not None
    assert andamento.exercicios_feitos == 1
    assert andamento.acertos == 1
    # lição de teste tem um único exercício com resposta correta → concluída
    assert andamento.concluido is True


def test_listar_tentativas_historico(db):
    ex = criar_exercicio(db, enunciado="Quanto é 2 + 2?", resposta_esperada="4")
    client.post("/api/tentativas", json={"exercicio_id": ex.id, "resposta_aluno": "4"})

    resposta = client.get("/api/tentativas?aluno_id=default")
    assert resposta.status_code == 200
    historico = resposta.json()
    assert isinstance(historico, list)
    assert any(
        t["exercicio_id"] == ex.id and t["correto"] is True for t in historico
    )


def test_upload_imagem_salva_em_uploads_e_retorna_url(db):
    from app.api.endpoints.attempts import UPLOAD_DIR

    conteudo = b"imagem-fake"
    resposta = client.post(
        "/api/tentativas/upload",
        files={"file": ("resolucao.png", conteudo, "image/png")},
    )
    assert resposta.status_code == 200
    url = resposta.json()["url"]
    assert url.startswith("/uploads/")
    nome = url.rsplit("/", 1)[-1]
    arquivo = UPLOAD_DIR / nome
    assert arquivo.exists()
    assert arquivo.read_bytes() == conteudo


def test_upload_imagem_no_caminho_api_bare(db):
    from app.api.endpoints.attempts import UPLOAD_DIR

    conteudo = b"imagem-fake-api-bare"
    resposta = client.post(
        "/api/upload",
        files={"file": ("resolucao-api.png", conteudo, "image/png")},
    )
    assert resposta.status_code == 200
    url = resposta.json()["url"]
    assert url.startswith("/uploads/")
    nome = url.rsplit("/", 1)[-1]
    arquivo = UPLOAD_DIR / nome
    assert arquivo.exists()
    assert arquivo.read_bytes() == conteudo
