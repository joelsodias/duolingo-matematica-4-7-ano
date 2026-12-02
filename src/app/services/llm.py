import os
from typing import Dict

import httpx
from dotenv import load_dotenv

load_dotenv()

_PROMPT_BASE = (
    "Você é um professor de matemática do ensino fundamental (4o ao 7o ano, currículo MEC). "
    "Avalie se a resolução do aluno está correta. Responda em português do Brasil.\n"
    "Enunciado: {enunciado}\n"
    "Resolução do aluno: {resolucao}\n"
    "Retorne um texto curto com: veredito (correto/incorreto/parcial), o erro apontado (se houver), "
    "especialmente erros de troca de sinal ao passar termos de lado, e uma explicação da matéria relevante."
)


def avaliar_resolucao(enunciado: str, resolucao_aluno: str) -> Dict[str, object]:
    """Avalia a resolução do aluno usando o provedor de IA online (Google Gemini).

    Retorna dicionário com as chaves: correto, feedback, explicacao_materia.
    Sem GEMINI_API_KEY configurada ou em caso de falha na chamada, retorna um
    dicionário de fallback (sem acessar a rede) para o app continuar funcionando.
    A chave é lida no momento da chamada para facilitar testes sem rede.
    """
    fallback: Dict[str, object] = {
        "correto": None,
        "feedback": "Avaliação por IA indisponível (GEMINI_API_KEY não configurada).",
        "explicacao_materia": "",
    }

    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    if not api_key:
        return fallback

    prompt = _PROMPT_BASE.format(enunciado=enunciado, resolucao=resolucao_aluno)

    try:
        with httpx.Client(timeout=30.0) as client:
            resposta = client.post(
                url,
                headers={"x-goog-api-key": api_key},
                json={"contents": [{"parts": [{"text": prompt}]}]},
            )
            resposta.raise_for_status()
            dados = resposta.json()
    except Exception as exc:  # rede, chave inválida, cota esgotada, etc.
        return {
            "correto": None,
            "feedback": f"Erro ao consultar a IA: {exc}",
            "explicacao_materia": "",
        }

    texto = ""
    try:
        texto = dados["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError):
        texto = str(dados)

    return {
        "correto": None,
        "feedback": texto.strip() or "Sem resposta da IA.",
        "explicacao_materia": "",
    }
