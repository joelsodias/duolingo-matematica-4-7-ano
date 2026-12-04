from app.services import llm
from app.services.llm import avaliar_resolucao
from tests.conftest import client


def test_avaliar_resolucao_retorna_chaves_esperadas(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    resultado = avaliar_resolucao("Quanto é 2 + 2?", "4")

    assert set(resultado.keys()) == {"correto", "feedback", "explicacao_materia"}
    assert resultado["correto"] is None or isinstance(resultado["correto"], bool)
    assert isinstance(resultado["feedback"], str)
    assert isinstance(resultado["explicacao_materia"], str)


def test_avaliar_resolucao_sem_chave_retorna_fallback_sem_rede(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    resultado = avaliar_resolucao("x/2 − 4/5 = 1/3 + x", "x = 26/15")

    assert resultado["correto"] is None
    assert "GEMINI_API_KEY" in resultado["feedback"]
    assert resultado["explicacao_materia"] == ""


def test_avaliar_resolucao_aponta_troca_de_sinal(monkeypatch):
    """Teste verbatim do brief da Task 6: a IA aponta troca de sinal."""
    class FakeModel:
        def generate_content(self, prompt):
            class FakeResp:
                text = "Erro: troca de sinal ao passar -4/5 do lado esquerdo para o direito — ele vira +4/5."
            return FakeResp()

    monkeypatch.setattr(llm, "modelo", FakeModel())
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    resultado = llm.avaliar_resolucao("x/2 − 4/5 = 1/3 + x", "x = 1/30")
    assert "troca de sinal" in resultado["feedback"].lower() or "sinal" in resultado["feedback"].lower()
    assert resultado["explicacao_materia"] != ""
    assert resultado["correto"] is False


def test_endpoint_ia_avaliar_retorna_avaliacao_da_ia(monkeypatch):
    class FakeModel:
        def generate_content(self, prompt):
            class FakeResp:
                text = (
                    "Veredito: Incorreto\n"
                    "Feedback: Erro: troca de sinal ao passar -4/5 do lado esquerdo para o direito — ele vira +4/5.\n"
                    "Explicacao da materia: transposicao de termos em equacoes do 1o grau."
                )
            return FakeResp()

    monkeypatch.setattr(llm, "modelo", FakeModel())
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")
    resposta = client.post(
        "/api/ia/avaliar",
        json={"enunciado": "x/2 − 4/5 = 1/3 + x", "resolucao_aluno": "x = 1/30"},
    )
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert set(corpo.keys()) == {"correto", "feedback", "explicacao_materia"}
    assert corpo["correto"] is False
    assert "sinal" in corpo["feedback"].lower()
    assert corpo["explicacao_materia"] != ""
