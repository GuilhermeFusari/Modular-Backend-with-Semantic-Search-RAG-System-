# frontend/Dockerfile
FROM python:3.9-slim

WORKDIR /app

# Instala as dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o código do frontend
COPY . .

# Expõe a porta do Streamlit
EXPOSE 8501

# Comando para rodar
CMD ["streamlit", "run", "frontend.py", "--server.address=0.0.0.0"]