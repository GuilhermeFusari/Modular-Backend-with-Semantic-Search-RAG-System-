import streamlit as st
import requests
import os

# --- Configurações ---
# Tenta pegar a URL do ambiente (Docker), senão usa localhost
API_URL = os.getenv("API_URL", "http://localhost:8000/api/v1")

# Configuração da Página
st.set_page_config(page_title="RAG Chat Pro", page_icon="🤖", layout="wide")
st.title("🤖 RAG Chat Pro: Converse com seus Docs")

# --- Debug de Conexão (Para garantir que o Docker está conversando) ---
# st.warning(f"DEBUG: Frontend conectando em: {API_URL}") 
# (Comentei para limpar a tela, descomente se der erro)

# --- Inicialização de Estado ---
if "token" not in st.session_state:
    st.session_state.token = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# ==========================================
# 🔐 BARRA LATERAL (AUTH & UPLOAD)
# ==========================================
with st.sidebar:
    st.header("⚙️ Painel de Controle")

    # --- CENÁRIO 1: USUÁRIO DESLOGADO ---
    if not st.session_state.token:
        # Abas para escolher entre Login ou Cadastro
        tab_login, tab_register = st.tabs(["Entrar", "Criar Conta"])

        # --- ABA DE LOGIN ---
        with tab_login:
            st.subheader("Bem-vindo de volta!")
            email_login = st.text_input("Email", key="login_email")
            password_login = st.text_input("Senha", type="password", key="login_pass")
            
            if st.button("Entrar", type="primary"):
                try:
                    # ROTA CORRIGIDA: /access-token
                    response = requests.post(
                        f"{API_URL}/access-token",
                        data={"username": email_login, "password": password_login}
                    )
                    
                    if response.status_code == 200:
                        st.session_state.token = response.json()["access_token"]
                        st.success("Logado com sucesso!")
                        st.rerun()
                    else:
                        st.error("Email ou senha incorretos.")
                except Exception as e:
                    st.error(f"Erro de conexão com a API: {e}")

        # --- ABA DE CADASTRO (NOVO!) ---
        with tab_register:
            st.subheader("Novo por aqui?")
            new_name = st.text_input("Nome Completo")
            new_email = st.text_input("Email", key="reg_email")
            new_pass = st.text_input("Senha", type="password", key="reg_pass")
            
            if st.button("Cadastrar"):
                if not new_email or not new_pass:
                    st.warning("Preencha email e senha.")
                else:
                    try:
                        # ROTA DE CRIAÇÃO: /users/
                        payload = {
                            "email": new_email,
                            "password": new_pass,
                            "full_name": new_name,
                            "is_active": True
                        }
                        res = requests.post(f"{API_URL}/users/", json=payload)
                        
                        if res.status_code == 201:
                            st.success("Conta criada! Vá na aba 'Entrar' e faça login.")
                        elif res.status_code == 400:
                            st.error("Este email já está cadastrado.")
                        else:
                            st.error(f"Erro: {res.text}")
                    except Exception as e:
                        st.error(f"Erro ao cadastrar: {e}")

    # --- CENÁRIO 2: USUÁRIO LOGADO ---
    else:
        st.success("✅ Você está logado")
        
        st.markdown("---")
        st.subheader("📂 Enviar Documentos")
        
        uploaded_file = st.file_uploader("Escolha um PDF ou TXT", type=["pdf", "txt"])
        
        if uploaded_file and st.button("Processar Arquivo"):
            with st.spinner("Enviando e vetorizando..."):
                headers = {"Authorization": f"Bearer {st.session_state.token}"}
                files = {"file": (uploaded_file.name, uploaded_file, uploaded_file.type)}
                
                try:
                    res = requests.post(f"{API_URL}/documents/upload", headers=headers, files=files)
                    if res.status_code == 201:
                        st.balloons()
                        st.success(f"Arquivo '{uploaded_file.name}' processado!")
                    else:
                        st.error(f"Erro no upload: {res.text}")
                except Exception as e:
                    st.error(f"Erro de conexão: {e}")

        st.markdown("---")
        if st.button("Sair (Logout)"):
            st.session_state.token = None
            st.session_state.messages = []
            st.rerun()

# ==========================================
# 💬 ÁREA PRINCIPAL (CHAT)
# ==========================================
if st.session_state.token:
    # 1. Exibe histórico de mensagens
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # 2. Caixa de entrada do usuário
    if prompt := st.chat_input("Pergunte algo sobre seus documentos..."):
        # Mostra pergunta do user
        st.chat_message("user").markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Chama a API
        with st.chat_message("assistant"):
            with st.spinner("Lendo documentos e gerando resposta..."):
                headers = {"Authorization": f"Bearer {st.session_state.token}"}
                try:
                    # ROTA DE CHAT: /documents/chat
                    res = requests.post(
                        f"{API_URL}/documents/chat",
                        headers=headers,
                        json={"query": prompt}
                    )
                    
                    if res.status_code == 200:
                        data = res.json()
                        answer = data["answer"]
                        sources = data.get("sources", [])
                        
                        # Exibe resposta
                        st.markdown(answer)
                        
                        # Exibe fontes (se houver)
                        if sources:
                            with st.expander("📚 Fontes consultadas"):
                                for src in sources:
                                    st.info(src[:300] + "...") # Corta textos muito longos
                                    
                        # Salva no histórico
                        st.session_state.messages.append({"role": "assistant", "content": answer})
                    else:
                        st.error(f"Erro na API: {res.text}")
                except Exception as e:
                    st.error(f"Erro de conexão: {e}")

else:
    # Tela de boas-vindas quando deslogado
    st.info("👈 Utilize o menu lateral para Entrar ou Criar sua conta.")
    st.markdown("""
    ### Bem-vindo ao RAG Chat Pro 🚀
    Este sistema permite que você converse com seus documentos PDF de forma privada e segura.
    
    **Como usar:**
    1. Crie uma conta ou faça login.
    2. Envie um arquivo PDF no menu lateral.
    3. Comece a fazer perguntas no chat!
    """)