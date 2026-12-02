from tests.conftest import client


def test_roteador_tentativas_registrado_em_api():
    resposta = client.get("/api/attempts/")
    assert resposta.status_code == 200
    assert "mensagem" in resposta.json()


def test_cors_permitido_em_rotas_api():
    resposta = client.get(
        "/api/attempts/", headers={"Origin": "http://localhost:8000"}
    )
    assert resposta.status_code == 200
    assert (
        resposta.headers.get("access-control-allow-origin") == "*"
        or resposta.headers.get("access-control-allow-origin") == "http://localhost:8000"
    )
