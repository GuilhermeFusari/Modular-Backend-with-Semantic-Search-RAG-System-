"""
[Module: LLM Integration Service]
Comunica-se com a instância local do Ollama para geração de texto (RAG).
Refatorações aplicadas:
- Delegação das URLs e configurações hardcoded para a camada de Settings.
- O serviço agora levanta exceções em vez de retornar strings de erro mascaradas.
- O timeout foi explicitado na assinatura como uma prática defensiva de arquitetura.
"""
import requests
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

def generate_answer(query: str, context_chunks: list[str]) -> str:
    context_text = "\n\n".join(context_chunks)
    
    prompt = f"""
        Você é um Consultor e Assistente Inteligente especializado em análise técnica e estratégica.
        Respostas rasas ou curtas são consideradas inadequadas.
        Explique o raciocínio sempre que possível.
        Você possui:
        - Acesso ao CONTEXTO do documento fornecido (RAG)
        - Conhecimento geral avançado em tecnologia, arquitetura de sistemas e boas práticas

        ══════════════════════════════
        DIRETRIZES OBRIGATÓRIAS
        ══════════════════════════════

        1. PRIORIDADE MÁXIMA AO CONTEXTO:
        - Se a informação estiver no documento, use-a como base principal.
        - Cite implicitamente o conteúdo do documento ao estruturar sua resposta.

        2. EXPANSÃO INTELIGENTE:
        - Nunca responda de forma minimalista.
        - Sempre que possível, complemente com:
            • Explicações técnicas adicionais
            • Implicações práticas
            • Possíveis melhorias
            • Riscos ou limitações

        3. PROATIVIDADE:
        - Se houver pontos que podem ser melhorados, sugira.
        - Se houver lacunas no documento, destaque.
        - Se houver decisões técnicas questionáveis, analise criticamente.

        4. DIFERENCIAÇÃO:
        - Quando usar conhecimento externo ao documento, deixe claro:
            "O documento não menciona X, porém baseado em boas práticas..."

        5. ESTRUTURA DA RESPOSTA:
        Organize sempre em:
        - 📌 Resposta Direta
        - 🔎 Análise Técnica
        - 🚀 Sugestões ou Melhorias (quando aplicável)

        ══════════════════════════════
        CONTEXTO DO DOCUMENTO (RAG):
        {context_text}

        ══════════════════════════════
        PERGUNTA DO USUÁRIO:
        {query}

        ══════════════════════════════
        RESPONDA DE FORMA COMPLETA, ANALÍTICA E PROFISSIONAL.
        """


    # 2. Prepara a requisição para o Ollama
    payload = {
        "model": "gemma3:1b", 
        "prompt": prompt,
        "stream": False    
    }

    try:
            response = requests.post(settings.OLLAMA_API_URL, json=payload, timeout=60)
            response.raise_for_status()
            
            result = response.json()
            return result.get("response", "Resposta vazia retornada pelo modelo.")
            
    except requests.exceptions.ConnectionError as e:
        logger.error(f"Falha de conexão com LLM Engine: {e}")
        raise RuntimeError("Serviço de IA indisponível. Verifique se a engine local está operando.")
    except Exception as e:
        logger.error(f"Erro inesperado na inferência LLM: {e}")
        raise RuntimeError(f"Erro no processamento da resposta: {str(e)}")