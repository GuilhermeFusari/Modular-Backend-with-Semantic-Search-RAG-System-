import streamlit as st
import requests
import os

# --- Configurações da API ---
# Tenta apanhar a URL do ambiente (Docker), senão usa localhost
API_URL = os.getenv("API_URL", "http://localhost:8000/api/v1")

# --- Configuração da Página ---
st.set_page_config(page_title="RAG Chat Pro", page_icon="🤖", layout="wide")

# Ocultar menu e rodapé padrão do Streamlit para um aspeto mais profissional
# (Mantendo o cabeçalho para não perder o botão da barra lateral!)
hide_st_style = """
            <style>
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            </style>
            """
st.markdown(hide_st_style, unsafe_allow_html=True)

# Título principal
st.title("🤖 RAG Chat Pro: Converse com os seus Docs")

# --- Inicialização de Estado da Sessão ---
if "token" not in st.session_state:
    st.session_state.token = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# ==========================================
# 🔐 BARRA LATERAL (AUTENTICAÇÃO & UPLOAD)
# ==========================================
with st.sidebar:
    st.header("⚙️ Painel de Controlo")

    # --- CENÁRIO 1: UTILIZADOR NÃO LOGADO ---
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
                    response = requests.post(
                        f"{API_URL}/access-token",
                        data={"username": email_login, "password": password_login}
                    )
                    
                    if response.status_code == 200:
                        st.session_state.token = response.json()["access_token"]
                        st.success("Sessão iniciada com sucesso!")
                        st.rerun()
                    else:
                        st.error("Email ou senha incorretos.")
                except Exception as e:
                    st.error(f"Erro de conexão com a API: {e}")

        # --- ABA DE CADASTRO ---
        with tab_register:
            st.subheader("Novo por aqui?")
            new_name = st.text_input("Nome Completo")
            new_email = st.text_input("Email", key="reg_email")
            new_pass = st.text_input("Senha", type="password", key="reg_pass")
            
            if st.button("Registar-se"):
                if not new_email or not new_pass:
                    st.warning("Preencha o email e a senha.")
                else:
                    try:
                        payload = {
                            "email": new_email,
                            "password": new_pass,
                            "full_name": new_name,
                            "is_active": True
                        }
                        res = requests.post(f"{API_URL}/users/", json=payload)
                        
                        if res.status_code == 201:
                            st.success("Conta criada! Vá à aba 'Entrar' e faça login.")
                        elif res.status_code == 409:
                            st.error("Este email já está registado.")
                        else:
                            st.error(f"Erro: {res.text}")
                    except Exception as e:
                        st.error(f"Erro ao registar: {e}")

    # --- CENÁRIO 2: UTILIZADOR LOGADO ---
    else:
        st.success("✅ Sessão Iniciada")
        
        st.markdown("---")
        st.subheader("📂 Enviar Documentos")
        
        uploaded_file = st.file_uploader("Escolha um PDF ou TXT", type=["pdf", "txt"])
        
        if uploaded_file and st.button("Processar Arquivo", type="primary"):
            with st.spinner("A enviar e a vetorizar o documento..."):
                headers = {"Authorization": f"Bearer {st.session_state.token}"}
                files = {"file": (uploaded_file.name, uploaded_file, uploaded_file.type)}
                
                try:
                    res = requests.post(f"{API_URL}/documents/upload", headers=headers, files=files)
                    if res.status_code == 201:
                        st.balloons()
                        st.success(f"Ficheiro '{uploaded_file.name}' processado com sucesso!")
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
# 💬 ÁREA PRINCIPAL (CHAT & BOAS VINDAS)
# ==========================================
if st.session_state.token:
    # 1. Exibe histórico de mensagens com Avatares personalizados
    for message in st.session_state.messages:
        avatar_icon = "🧑‍💻" if message["role"] == "user" else "🤖"
        with st.chat_message(message["role"], avatar=avatar_icon):
            st.markdown(message["content"])

    # 2. Caixa de entrada do utilizador
    if prompt := st.chat_input("Pergunte algo sobre os seus documentos..."):
        
        # Exibe a pergunta do utilizador
        st.chat_message("user", avatar="🧑‍💻").markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Processamento da resposta da IA
        with st.chat_message("assistant", avatar="🤖"):
            
            # Novo componente Status (Visual muito mais profissional que o spinner)
            with st.status("A analisar os documentos e a gerar resposta...", expanded=True) as status:
                st.write("🔍 A procurar trechos relevantes na base de dados...")
                headers = {"Authorization": f"Bearer {st.session_state.token}"}
                
                try:
                    res = requests.post(
                        f"{API_URL}/documents/chat",
                        headers=headers,
                        json={"query": prompt}
                    )
                    
                    if res.status_code == 200:
                        st.write("💡 A formular a resposta com Inteligência Artificial...")
                        data = res.json()
                        answer = data["answer"]
                        sources = data.get("sources", [])
                        
                        # Conclui o status visual
                        status.update(label="Resposta gerada com sucesso!", state="complete", expanded=False)
                        
                        # Exibe a resposta final fora do bloco de status
                        st.markdown(answer)
                        
                        # Exibe fontes (se houver) em formato expansível
                        if sources:
                            with st.expander("📚 Fontes consultadas no documento"):
                                for i, src in enumerate(sources, 1):
                                    st.info(f"**Trecho {i}:**\n\n{src[:400]}...") # Limita o tamanho exibido
                                    
                        # Salva no histórico
                        st.session_state.messages.append({"role": "assistant", "content": answer})
                        
                    elif res.status_code == 503:
                        status.update(label="Serviço Indisponível", state="error", expanded=False)
                        st.error("A inteligência artificial local não está a responder. Verifique se a engine está ligada.")
                    else:
                        status.update(label="Erro no servidor", state="error", expanded=False)
                        st.error(f"Erro na API: {res.text}")
                        
                except Exception as e:
                    status.update(label="Falha de conexão", state="error", expanded=False)
                    st.error(f"Erro de conexão: {e}")

else:
    # --- TELA DE BOAS VINDAS (ESTILIZADA) ---
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown(
            """
            <div style='text-align: center;'>
                <h1 style='font-size: 3em;'>Bem-vindo ao RAG Chat Pro 🚀</h1>
                <p style='font-size: 1.2em; color: #64748b;'>
                    A sua plataforma de inteligência artificial privada.<br>
                    Converse com os seus documentos PDF de forma segura e contextualizada.
                </p>
            </div>
            <br>
            """, 
            unsafe_allow_html=True
        )
        
        st.info("👈 Utilize o painel lateral para **Entrar** ou **Criar a sua conta**.")
        
        st.markdown("---")
        st.markdown("### 🛠️ Como funciona:")
        st.markdown("**1. Crie uma conta:** Os seus dados são isolados e totalmente seguros.")
        st.markdown("**2. Faça o Upload:** Envie os seus relatórios, contratos ou livros em PDF.")
        st.markdown("**3. Extraia o Conhecimento:** Faça perguntas complexas e deixe a IA analisar o contexto instantaneamente.")