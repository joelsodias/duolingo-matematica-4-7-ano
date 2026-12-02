from app.services.llm import avaliar_resolucao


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
