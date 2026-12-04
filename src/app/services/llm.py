import os
from typing import Dict, Optional

from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

# Nome do modelo Gemini (sobrescrevível via variável de ambiente).
_MODELO_NOME = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")

# Instância do modelo Gemini. A chave da API é configurada a cada chamada em
# avaliar_resolucao (lida do ambiente no momento da chamada, o que facilita
# testes sem rede). Em testes, este atributo do módulo pode ser substituído
# por um fake via monkeypatch.setattr(llm, "modelo", FakeModel()).
modelo = genai.GenerativeModel(_MODELO_NOME)

_PROMPT_SISTEMA = (
    "Você é um professor de matemática do ensino fundamental (4o ao 7o ano, currículo MEC). "
    "Avalie se a resolução do aluno está correta e responda em português do Brasil.\n\n"
    "Enunciado: {enunciado}\n"
    "Resolução do aluno: {resolucao}\n\n"
    "Instruções:\n"
    "1. Diga se a resolução está correta ou incorreta (veredito).\n"
    "2. Se estiver errada, aponte o erro específico — em especial trocas de sinal ao "
    "passar termos de um lado para o outro da equação (ex.: -4/5 vira +4/5).\n"
    "3. Explique a matéria relevante de forma didática para o ano do aluno.\n\n"
    "Formato da resposta:\n"
    "Veredito: Correto | Incorreto | Parcial\n"
    "Feedback: <texto curto com o erro apontado, se houver>\n"
    "Explicacao da materia: <explicação do conteúdo>\n"
)

_FALLBACK_SEM_CHAVE = {
    "correto": None,
    "feedback": "IA indisponível: GEMINI_API_KEY não configurada.",
    "explicacao_materia": "",
}


def _chave_configurada() -> bool:
    """Devolve True quando a GEMINI_API_KEY está disponível no ambiente."""
    return bool(os.getenv("GEMINI_API_KEY"))


def _extrair_campo(texto: str, marcador: str) -> str:
    """Devolve o texto que vem após 'Marcador:' numa linha, ou '' se não houver."""
    for linha in texto.splitlines():
        if marcador in linha.lower():
            _, _, resto = linha.partition(":")
            return resto.strip()
    return ""


def _interpretar_veredito(texto: str) -> Optional[bool]:
    """Infere o booleano de correção a partir do texto livre da IA."""
    t = texto.lower()
    if "incorreto" in t or t.lstrip().startswith("erro"):
        return False
    if "correto" in t:
        return True
    return None


def avaliar_resolucao(enunciado: str, resolucao_aluno: str) -> Dict[str, object]:
    """Avalia a resolução do aluno usando o Google Gemini.

    Retorna dicionário com as chaves: correto (bool | None), feedback (str),
    explicacao_materia (str). Sem GEMINI_API_KEY ou em caso de falha na chamada
    (rede, cota, chave inválida), devolve um dicionário de fallback sem acessar
    a rede, para o app continuar funcionando.
    """
    if not _chave_configurada():
        return dict(_FALLBACK_SEM_CHAVE)

    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    prompt = _PROMPT_SISTEMA.format(enunciado=enunciado, resolucao=resolucao_aluno)

    try:
        resposta = modelo.generate_content(prompt)
        texto = (getattr(resposta, "text", None) or "").strip()
    except Exception as exc:  # rede, cota esgotada, chave inválida, etc.
        return {
            "correto": None,
            "feedback": f"IA indisponível: não foi possível consultar o Google Gemini ({exc}).",
            "explicacao_materia": "",
        }

    if not texto:
        return {
            "correto": None,
            "feedback": "IA indisponível: resposta vazia do Google Gemini.",
            "explicacao_materia": "",
        }

    feedback = _extrair_campo(texto, "feedback") or texto
    explicacao_materia = (
        _extrair_campo(texto, "explicacao da materia")
        or _extrair_campo(texto, "explicação da matéria")
        or _extrair_campo(texto, "materia")
        or texto
    )
    correto = _interpretar_veredito(texto)

    return {
        "correto": correto,
        "feedback": feedback,
        "explicacao_materia": explicacao_materia,
    }
