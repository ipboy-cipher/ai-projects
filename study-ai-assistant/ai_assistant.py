import os

from dotenv import load_dotenv
import google.generativeai as gemini
from openai import OpenAI

load_dotenv()


def summarize_with_openai(text: str, mode: str) -> str:
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    prompt = build_prompt(text, mode)
    response = client.chat.completions.create(
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[
            {"role": "system", "content": "Você é um assistente de estudos claro e educativo."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.4,
    )
    return response.choices[0].message.content


def summarize_with_gemini(text: str, mode: str) -> str:
    gemini.configure(api_key=os.getenv("GOOGLE_API_KEY"))
    model = gemini.GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-2.0-flash"))
    return model.generate_content(build_prompt(text, mode)).text


def build_prompt(text: str, mode: str) -> str:
    instructions = {
        "Resumo": "Faça um resumo estruturado em tópicos e explique os conceitos principais.",
        "Perguntas": "Crie 10 perguntas de revisão com respostas curtas.",
        "Flashcards": "Crie flashcards no formato Pergunta: ... | Resposta: ...",
    }
    return f"{instructions[mode]}\n\nConteúdo:\n{text[:15000]}"


def generate_study_content(text: str, mode: str) -> str:
    if not text.strip():
        raise ValueError("Insira um conteúdo antes de continuar.")

    openai_key = os.getenv("OPENAI_API_KEY")
    google_key = os.getenv("GOOGLE_API_KEY")

    if openai_key:
        try:
            return summarize_with_openai(text, mode)
        except Exception as openai_error:
            if google_key:
                try:
                    return summarize_with_gemini(text, mode)
                except Exception:
                    raise RuntimeError("OpenAI e Gemini falharam. Verifique as chaves e a conexão.") from openai_error
            raise RuntimeError("OpenAI falhou e o fallback Gemini não está configurado.") from openai_error

    if google_key:
        return summarize_with_gemini(text, mode)

    raise RuntimeError("Configure OPENAI_API_KEY ou GOOGLE_API_KEY no arquivo .env.")
