from sentence_transformers import SentenceTransformer

class RAGModel:
    def __init__(self):
        # Carrega o modelo "all-MiniLM-L6-v2"
        # É pequeno (80MB), rápido e roda bem na CPU
        print("🤖 Iniciando carregamento do modelo de IA (SentenceTransformer)...")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        print("✅ Modelo de IA carregado e pronto para vetorizar!")

    def get_embedding(self, text: str) -> list[float]:
        """
        Recebe um texto (string) e devolve uma lista de 384 números float.
        """
        # O modelo devolve numpy array, convertemos para lista pro Python/JSON entender
        embedding = self.model.encode(text)
        return embedding.tolist()

# Instância Singleton (para carregar o modelo só 1 vez na memória)
rag_model = RAGModel()