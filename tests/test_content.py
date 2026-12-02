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
