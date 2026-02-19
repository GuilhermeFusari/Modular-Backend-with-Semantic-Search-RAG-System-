import requests
import json

# URL especial para acessar o Windows de dentro do Docker
OLLAMA_API_URL = "http://host.docker.internal:11434/api/generate"

def generate_answer(query: str, context_chunks: list[str]) -> str:
    """
    Monta o prompt e chama o Ollama local para gerar a resposta.
    """
    
    # 1. Monta o Prompt (A "Receita")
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
        print("🤖 Enviando pergunta para o Llama 3 local...")
        response = requests.post(OLLAMA_API_URL, json=payload, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        return result.get("response", "Erro: Resposta vazia do modelo.")
        
    except requests.exceptions.ConnectionError:
        return "Erro: Não consegui conectar ao Ollama. Verifique se ele está rodando no Windows."
    except Exception as e:
        return f"Erro na geração: {str(e)}"