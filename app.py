import json
from datetime import datetime
import streamlit as st
from google import genai
from google.genai import types

# Configuração da página
st.set_page_config(page_title="Copiloto AAI", page_icon="✨", layout="wide")


def obter_secret_api_key():
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        return ""


# --- ESTADOS INICIAIS DA SESSÃO ---
if "aba_ativa" not in st.session_state:
    st.session_state.aba_ativa = "Pós-Reunião & CRM"
if "historico" not in st.session_state:
    st.session_state.historico = []
if "nome_assessor" not in st.session_state:
    st.session_state.nome_assessor = ""
if "estilo_escrita" not in st.session_state:
    st.session_state.estilo_escrita = "Equilibrado (profissional e próximo)"
if "assinatura_padrao" not in st.session_state:
    st.session_state.assinatura_padrao = ""
if "api_key" not in st.session_state:
    st.session_state.api_key = obter_secret_api_key()

# --- TUTORIAIS CONTEXTUAIS POR ABA ---
TUTORIAIS = {
    "Pós-Reunião & CRM": """
    **Para que serve esta aba:**
    Logo após terminar uma ligação ou reunião, despeje tudo o que foi conversado (por áudio ou texto) e receba 3 entregas prontas:
    1. **Mensagem para o Cliente:** Texto limpo e sem economês para copiar no WhatsApp ou e-mail.
    2. **Registro para o CRM:** Resumo técnico e impessoal para compliance.
    3. **Pendências:** Checklist das tarefas combinadas.

    ⚠️ **Compliance:** Use apenas o primeiro nome do cliente. Nunca insira sobrenome, CPF ou número da conta.
    """,
    "Tradutor de Economês": """
    **Para que serve esta aba:**
    Quando sai uma notícia forte (Selic, dólar, queda da Bolsa), cole o texto aqui, escolha o perfil do cliente e receba uma explicação calma de 2 parágrafos pronta para o WhatsApp.
    """,
    "Análise de Documentos": """
    **Para que serve esta aba:**
    - **Modo Leitor (1 PDF):** Suba a lâmina de um fundo ou relatório da corretora para receber o resumo em português claro + glossário de termos técnicos.
    - **Modo Comparador (2 PDFs):** Ative a opção de comparar para subir dois fundos/relatórios lado a lado e gerar uma tabela comparativa de taxas, riscos e liquidez.

    ⚠️ **Compliance:** Não suba extratos com dados pessoais do cliente.
    """,
    "Preparador de Prospecção": """
    **Para que serve esta aba:**
    Antes de atender um lead novo, descreva o perfil dele e o principal medo esperado. A IA monta 3 perguntas abertas para quebrar o gelo e respostas elegantes para objeções.
    """,
    "Reativação de Carteira": """
    **Para que serve esta aba:**
    Para clientes com quem você não fala há meses. Escolha o tempo sem contato, dê um gancho rápido e receba 2 opções de mensagem natural que não parecem robô.
    """,
    "Gerador de Posts": """
    **Para que serve esta aba:**
    Transforme um tema ou notícia em um post educativo para LinkedIn ou Instagram, já respeitando as regras da CVM (sem promessas de rentabilidade ou recomendação direta).
    """,
}


@st.dialog("📘 Como usar esta aba", width="medium")
def abrir_tutorial_aba(nome_aba):
    st.markdown(f"### {nome_aba}")
    st.markdown(TUTORIAIS.get(nome_aba, ""))
    if st.button("Entendi", type="primary", use_container_width=True):
        st.rerun()


def cabecalho_aba(icone, titulo, subtitulo, mostrar_tutorial=True):
    if mostrar_tutorial:
        col_tit, col_ajuda = st.columns([6, 1])
        with col_tit:
            st.title(f"{icone} {titulo}")
            st.caption(subtitulo)
        with col_ajuda:
            st.write("")
            if st.button("❓ Tutorial", key=f"tut_{titulo}", use_container_width=True):
                abrir_tutorial_aba(titulo)
    else:
        st.title(f"{icone} {titulo}")
        st.caption(subtitulo)


def aviso_compliance(texto, escuro):
    if escuro:
        bg, borda, cor = "#3B2608", "#B45309", "#FEF3C7"
    else:
        bg, borda, cor = "#FEFCE8", "#FACC15", "#854D0E"
    st.markdown(
        f"""
        <div style="
            background-color: {bg};
            border: 1px solid {borda};
            color: {cor};
            padding: 12px 16px;
            border-radius: 10px;
            font-size: 14px;
            margin-bottom: 16px;
        ">
            ⚠️ <strong>Aviso de Compliance:</strong> {texto}
        </div>
        """,
        unsafe_allow_html=True,
    )


def salvar_no_historico(ferramenta, resumo_curto, blocos):
    st.session_state.historico.insert(
        0,
        {
            "hora": datetime.now().strftime("%H:%M"),
            "ferramenta": ferramenta,
            "resumo": resumo_curto,
            "blocos": blocos,
        },
    )


def chamar_gemini(api_key, conteudos):
    client = genai.Client(api_key=api_key)
    resposta = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=conteudos,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return json.loads(resposta.text)


# --- MENU LATERAL ---
with st.sidebar:
    st.markdown("### ✨ Copiloto AAI")
    st.caption("FERRAMENTAS")

    ferramentas = [
        ("Pós-Reunião & CRM", "📋"),
        ("Tradutor de Economês", "🌐"),
        ("Análise de Documentos", "📄"),
        ("Preparador de Prospecção", "👤"),
        ("Reativação de Carteira", "🤝"),
        ("Gerador de Posts", "📱"),
    ]

    for nome_aba, icone in ferramentas:
        tipo_btn = "primary" if st.session_state.aba_ativa == nome_aba else "secondary"
        if st.button(f"{icone}  {nome_aba}", key=f"nav_{nome_aba}", type=tipo_btn, use_container_width=True):
            st.session_state.aba_ativa = nome_aba
            st.rerun()

    st.divider()
    st.caption("CONTA & SISTEMA")

    qtd_hist = len(st.session_state.historico)
    label_hist = f"Histórico da Sessão ({qtd_hist})" if qtd_hist > 0 else "Histórico da Sessão"

    sistema_itens = [
        ("Histórico da Sessão", "🕒", label_hist),
        ("Meu Perfil & Configurações", "⚙️", "Meu Perfil & Config."),
        ("Feedback & Suporte", "💬", "Feedback & Suporte"),
    ]

    for id_aba, icone, texto_btn in sistema_itens:
        tipo_btn = "primary" if st.session_state.aba_ativa == id_aba else "secondary"
        if st.button(f"{icone}  {texto_btn}", key=f"nav_{id_aba}", type=tipo_btn, use_container_width=True):
            st.session_state.aba_ativa = id_aba
            st.rerun()

    st.divider()
    modo_escuro = st.toggle("🌙 Modo Escuro", value=False, key="modo_escuro")

    exibir_nome = st.session_state.nome_assessor.strip() or "Assessor de Investimentos"
    inicial = exibir_nome[0].upper()
    st.markdown(
        f"""
        <div class="perfil-box">
            <div class="perfil-avatar">{inicial}</div>
            <div style="font-size: 13px; font-weight: 500; color: #F8FAFC;">{exibir_nome}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# --- CSS DINÂMICO (MODO CLARO vs MODO ESCURO AZUL-MARINHO) ---
if modo_escuro:
    bg_app = "#0B1120"
    bg_sidebar = "#070B14"
    bg_card = "#111C33"
    border_card = "#26354F"
    text_main = "#F1F5F9"
    text_muted = "#94A3B8"
    bg_input = "#17233B"
    text_input = "#F8FAFC"
    placeholder_color = "#94A3B8"
    btn_sec_bg = "#1E293B"
    btn_sec_text = "#E2E8F0"
else:
    bg_app = "#F8FAFC"
    bg_sidebar = "#0F172A"
    bg_card = "#FFFFFF"
    border_card = "#CBD5E1"
    text_main = "#0F172A"
    text_muted = "#475569"
    bg_input = "#FFFFFF"
    text_input = "#0F172A"
    placeholder_color = "#64748B"
    btn_sec_bg = "#FFFFFF"
    btn_sec_text = "#0F172A"

st.markdown(
    f"""
    <style>
    #MainMenu {{visibility: hidden;}}
footer {{visibility: hidden;}}
[data-testid="stToolbarActions"] {{visibility: hidden;}}
header[data-testid="stHeader"] {{background: transparent !important;}}
[data-testid="stExpandSidebarButton"] {{visibility: visible !important; color: {text_main} !important;}}

    /* === ÁREA PRINCIPAL === */
    .stApp, [data-testid="stMain"] {{
        background-color: {bg_app};
        color: {text_main};
    }}
    [data-testid="stMain"] h1,
    [data-testid="stMain"] h2,
    [data-testid="stMain"] h3,
    [data-testid="stMain"] h4,
    [data-testid="stMain"] p,
    [data-testid="stMain"] label,
    [data-testid="stMain"] li {{
        color: {text_main};
    }}
    [data-testid="stMain"] [data-testid="stCaptionContainer"] p {{
        color: {text_muted};
    }}

    /* Cards com borda suave */
    [data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {bg_card};
        border: 1px solid {border_card} !important;
        border-radius: 12px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.10);
    }}

    /* Inputs, Textarea e Selectbox */
    [data-testid="stMain"] textarea,
    [data-testid="stMain"] input[type="text"],
    [data-testid="stMain"] input[type="password"],
    [data-testid="stMain"] [data-baseweb="input"] > div {{
        background-color: {bg_input} !important;
        color: {text_input} !important;
        border-color: {border_card} !important;
        border-radius: 8px !important;
    }}
    [data-testid="stMain"] textarea::placeholder,
    [data-testid="stMain"] input::placeholder {{
        color: {placeholder_color} !important;
        opacity: 1 !important;
    }}
    [data-testid="stMain"] [data-baseweb="select"] > div {{
        background-color: {bg_input} !important;
        color: {text_input} !important;
        border: 1px solid {border_card} !important;
        border-radius: 8px !important;
    }}
    [data-testid="stMain"] [data-baseweb="select"] svg {{
        fill: {text_main} !important;
    }}

    /* Botão secundário */
    [data-testid="stMain"] button[kind="secondary"] {{
        background-color: {btn_sec_bg};
        border: 1px solid {border_card};
        color: {btn_sec_text};
        border-radius: 8px;
        font-weight: 500;
    }}
    [data-testid="stMain"] button[kind="secondary"] p {{
        color: {btn_sec_text} !important;
    }}

    /* Botão principal azul */
    [data-testid="stMain"] button[kind="primary"] {{
        background-color: #2563EB;
        border: none;
        border-radius: 8px;
        font-weight: 600;
        padding: 0.6rem 1rem;
        color: #FFFFFF !important;
    }}
    [data-testid="stMain"] button[kind="primary"]:hover {{
        background-color: #1D4ED8;
    }}
    [data-testid="stMain"] button[kind="primary"] p {{
        color: #FFFFFF !important;
    }}

    /* === BARRA LATERAL === */
    [data-testid="stSidebar"] {{
        background-color: {bg_sidebar};
        border-right: 1px solid #1E293B;
    }}
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label {{
        color: #E2E8F0 !important;
    }}
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
        color: #64748B !important;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.08em;
    }}
    [data-testid="stSidebar"] hr {{
        border-color: #1E293B !important;
    }}
    [data-testid="stSidebar"] button[kind="secondary"],
    [data-testid="stSidebar"] button[kind="primary"] {{
        display: flex !important;
        justify-content: flex-start !important;
        text-align: left !important;
        padding: 0.5rem 0.8rem;
        border-radius: 8px;
        width: 100%;
        border: none;
    }}
    [data-testid="stSidebar"] button[kind="secondary"] {{
        background-color: transparent;
        font-weight: 500;
    }}
    [data-testid="stSidebar"] button[kind="secondary"]:hover {{
        background-color: #1E293B;
    }}
    [data-testid="stSidebar"] button[kind="primary"] {{
        background-color: #2563EB;
        font-weight: 600;
    }}
    [data-testid="stSidebar"] button[kind="primary"] p {{
        color: #FFFFFF !important;
    }}

    /* Cartão de perfil no rodapé */
    .perfil-box {{
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 10px 12px;
        background-color: #1E293B;
        border-radius: 10px;
        margin-top: 8px;
    }}
    .perfil-avatar {{
        width: 34px;
        height: 34px;
        border-radius: 50%;
        background-color: #2563EB;
        color: #FFFFFF;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 14px;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

aba = st.session_state.aba_ativa
api_key = st.session_state.api_key
assinatura = st.session_state.assinatura_padrao.strip() or st.session_state.nome_assessor.strip() or "seu assessor"
estilo = st.session_state.estilo_escrita


def checar_api_key():
    if not api_key:
        st.error("Vá em **⚙️ Meu Perfil & Config.** no menu esquerdo e cole sua Chave da API do Gemini.")
        return False
    return True


# ==============================================================================
# ABA 1: PÓS-REUNIÃO & CRM
# ==============================================================================
if aba == "Pós-Reunião & CRM":
    cabecalho_aba(
        "📋",
        "Pós-Reunião & CRM",
        "Transforme áudios ou anotações soltas em follow-up profissional, registro de compliance e checklist de tarefas.",
    )
    aviso_compliance(
        "Use apenas o primeiro nome do cliente. Não insira sobrenome, CPF ou número da conta.",
        modo_escuro,
    )

    with st.container(border=True):
        st.subheader("Dados da Reunião")
        c_nome, c_tipo, c_perfil, c_data = st.columns([1.3, 1.8, 1.3, 1.4])

        with c_nome:
            primeiro_nome = st.text_input("Primeiro nome do cliente (opcional)", placeholder="Ex: Carlos")

        with c_tipo:
            tipo_sel = st.selectbox(
                "Tipo de reunião",
                ["Revisão Periódica de Carteira", "Alocação / Resgate", "Primeira Reunião (Onboarding)", "Alinhamento Rápido", "Outro"],
            )
            tipo_reuniao = (
                st.text_input("Qual foi o tipo de reunião?", placeholder="Ex: Planejamento sucessório...")
                if tipo_sel == "Outro"
                else tipo_sel
            )

        with c_perfil:
            perfil_cliente = st.selectbox("Perfil do cliente", ["Conservador", "Moderado", "Arrojado"])

        with c_data:
            data_proximo = st.text_input("Próximo encontro (opcional)", placeholder="Ex: 15/01/2027 ou Março")

        col_audio, col_texto = st.columns(2)
        with col_audio:
            audio_gravado = st.audio_input("🎙️ Gravar Áudio da Reunião")
        with col_texto:
            anotacoes = st.text_area(
                "Ou digite/cole suas anotações",
                height=110,
                placeholder="Ex: CDB de 50k vencendo, cliente aprovou realocar em Tesouro IPCA+ e FIIs...",
            )

        col_tom, col_troca, col_btn = st.columns([2, 2, 1.5])
        with col_tom:
            tom = st.radio("Tom da mensagem:", ["WhatsApp (próximo)", "E-mail (formal)"], horizontal=True)
        with col_troca:
            houve_troca = st.toggle("Houve troca na carteira?", value=True)
        with col_btn:
            st.write("")
            gerar = st.button("⚡ Gerar Resumo", type="primary", use_container_width=True)

    if gerar:
        if not checar_api_key():
            pass
        elif tipo_sel == "Outro" and not tipo_reuniao.strip():
            st.error("Digite qual foi o tipo de reunião no campo 'Outro'.")
        elif not audio_gravado and not anotacoes.strip():
            st.error("Grave um áudio ou escreva alguma anotação para analisar.")
        else:
            with st.spinner("Ouvindo e estruturando o resumo..."):
                try:
                    nome_str = primeiro_nome.strip() or "Não informado"
                    data_str = data_proximo.strip() or "Não definida"
                    prompt = f"""
                    Você é um assistente sênior de um Assessor de Investimentos (AAI).
                    Estilo de escrita preferido do assessor: {estilo}. Assinatura: {assinatura}.
                    Contexto: Primeiro nome: {nome_str} | Tipo: {tipo_reuniao} | Perfil: {perfil_cliente} | Movimentação: {"Sim" if houve_troca else "Não"} | Tom: {tom} | Próximo encontro: {data_str}.
                    Regras: nunca invente números, ativos ou datas; nunca faça recomendações por conta própria. Se o primeiro nome foi informado, cumprimente-o na mensagem (no CRM mantenha impessoal). Se o próximo encontro foi informado, inclua nos 3 blocos.
                    Retorne EXATAMENTE um JSON válido:
                    {{
                      "mensagem_cliente": "Texto pronto para enviar ao cliente.",
                      "registro_crm": "Texto técnico, impessoal e em tópicos para o CRM.",
                      "pendencias": ["Tarefa 1", "Tarefa 2"]
                    }}
                    """
                    conteudos = [prompt]
                    if anotacoes.strip():
                        conteudos.append(f"Anotações:\n{anotacoes}")
                    if audio_gravado is not None:
                        conteudos.append(types.Part.from_bytes(data=audio_gravado.read(), mime_type="audio/wav"))

                    dados = chamar_gemini(api_key, conteudos)
                    salvar_no_historico(
                        "Pós-Reunião & CRM",
                        f"{tipo_reuniao} ({perfil_cliente})",
                        {
                            "Mensagem para o Cliente": dados.get("mensagem_cliente", ""),
                            "Registro para o CRM": dados.get("registro_crm", ""),
                            "Pendências": "\n".join(f"- {p}" for p in dados.get("pendencias", [])),
                        },
                    )

                    st.subheader("✨ Resultados Gerados")
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        with st.container(border=True):
                            st.markdown("#### 💬 Mensagem para o Cliente")
                            st.code(dados.get("mensagem_cliente", ""), language=None, wrap_lines=True)
                    with c2:
                        with st.container(border=True):
                            st.markdown("#### 📋 Registro para o CRM")
                            st.code(dados.get("registro_crm", ""), language=None, wrap_lines=True)
                    with c3:
                        with st.container(border=True):
                            st.markdown("#### ✅ Pendências e Próximos Passos")
                            for item in dados.get("pendencias", []):
                                st.checkbox(item)
                except Exception as e:
                    st.error(f"Erro ao gerar resumo: {e}")

# ==============================================================================
# ABA 2: TRADUTOR DE ECONOMÊS
# ==============================================================================
elif aba == "Tradutor de Economês":
    cabecalho_aba(
        "🌐",
        "Tradutor de Economês",
        "Transforme notícias complexas ou quedas do mercado em explicações calmas e claras para o WhatsApp.",
    )

    with st.container(border=True):
        noticia = st.text_area(
            "Cole a notícia, relatório ou fato do mercado",
            height=130,
            placeholder="Ex: Copom subiu a Selic em 0,50 p.p. e sinalizou cautela com o cenário fiscal...",
        )
        c1, c2, c3 = st.columns([2, 2, 1.5])
        with c1:
            perfil = st.selectbox("Perfil do cliente", ["Conservador", "Moderado", "Arrojado"])
        with c2:
            obj_sel = st.selectbox("Objetivo da mensagem", ["Acalmar o cliente", "Explicar oportunidade", "Informativo rápido", "Outro"])
            objetivo = (
                st.text_input("Explique o objetivo da mensagem", placeholder="Ex: Explicar por que não vale a pena resgatar agora...")
                if obj_sel == "Outro"
                else obj_sel
            )
        with c3:
            st.write("")
            gerar_trad = st.button("⚡ Traduzir", type="primary", use_container_width=True)

    if gerar_trad:
        if not checar_api_key():
            pass
        elif obj_sel == "Outro" and not objetivo.strip():
            st.error("Explique o objetivo da mensagem no campo 'Outro'.")
        elif not noticia.strip():
            st.error("Cole alguma notícia ou cenário de mercado para traduzir.")
        else:
            with st.spinner("Traduzindo para linguagem simples..."):
                try:
                    prompt = f"""
                    Você é um assistente de um Assessor de Investimentos. Estilo: {estilo}. Assinatura: {assinatura}.
                    Traduza o fato abaixo para um cliente {perfil}, objetivo: {objetivo}.
                    Regras: máximo 2 parágrafos curtos, zero jargão sem explicação, tom sereno, sem recomendação direta.
                    Retorne EXATAMENTE um JSON válido:
                    {{
                      "mensagem_whatsapp": "Explicação pronta para enviar no WhatsApp.",
                      "frase_abertura_conversa": "1 pergunta curta no final para convidar o cliente a conversar."
                    }}
                    Fato: {noticia}
                    """
                    dados = chamar_gemini(api_key, [prompt])
                    salvar_no_historico(
                        "Tradutor de Economês",
                        f"{objetivo} ({perfil})",
                        {
                            "Explicação WhatsApp": dados.get("mensagem_whatsapp", ""),
                            "Gancho de fechamento": dados.get("frase_abertura_conversa", ""),
                        },
                    )
                    col1, col2 = st.columns([2, 1])
                    with col1:
                        with st.container(border=True):
                            st.markdown("#### 💬 Explicação pronta para WhatsApp")
                            st.code(dados.get("mensagem_whatsapp", ""), language=None, wrap_lines=True)
                    with col2:
                        with st.container(border=True):
                            st.markdown("#### 💡 Gancho de fechamento")
                            st.code(dados.get("frase_abertura_conversa", ""), language=None, wrap_lines=True)
                except Exception as e:
                    st.error(f"Erro ao traduzir: {e}")

# ==============================================================================
# ABA 3: ANÁLISE DE DOCUMENTOS (LEITOR + COMPARADOR DE PDF)
# ==============================================================================
elif aba == "Análise de Documentos":
    cabecalho_aba(
        "📄",
        "Análise de Documentos",
        "Resuma lâminas de fundos e relatórios em português claro, ou compare dois documentos lado a lado.",
    )
    aviso_compliance("Não suba extratos com nome completo, CPF ou número de conta do cliente.", modo_escuro)

    opcoes_detalhamento = [
        "⚡ Curto e direto (ideal para WhatsApp)",
        "📘 Equilibrado e didático (explicação clara, sem jargões)",
        "🔍 Detalhado e aprofundado (análise completa com contexto)",
        "📊 Técnico / Avançado (mantém termos de mercado)",
    ]

    with st.container(border=True):
        modo_comparar = st.toggle("⚖️ Comparar dois documentos (PDF x PDF)", value=False)

        if not modo_comparar:
            pdf_unico = st.file_uploader("Suba o arquivo PDF (lâmina, relatório ou material técnico)", type=["pdf"])
            c1, c2, c3 = st.columns([2, 2, 1.3])
            with c1:
                foco_sel = st.selectbox(
                    "Foco da análise",
                    ["Visão Geral para o Cliente", "Riscos e Pontos de Atenção", "Rentabilidade, Taxas e Liquidez", "Outro"],
                )
                foco = (
                    st.text_input("Qual foco você quer na análise?", placeholder="Ex: Taxa de performance e prazo de resgate...")
                    if foco_sel == "Outro"
                    else foco_sel
                )
            with c2:
                detalhamento = st.selectbox("Nível de detalhamento", opcoes_detalhamento, index=1, key="det_unico")
            with c3:
                st.write("")
                gerar_pdf = st.button("⚡ Analisar Documento", type="primary", use_container_width=True)
        else:
            u1, u2 = st.columns(2)
            with u1:
                pdf_a = st.file_uploader("📄 Documento A (PDF)", type=["pdf"], key="pdf_a")
            with u2:
                pdf_b = st.file_uploader("📄 Documento B (PDF)", type=["pdf"], key="pdf_b")

            c1, c2, c3 = st.columns([2, 2, 1.3])
            with c1:
                foco_comp = st.text_input(
                    "Critério principal da comparação (opcional)",
                    placeholder="Ex: Risco, taxa de administração, liquidez e perfil ideal",
                )
            with c2:
                detalhamento = st.selectbox("Nível de detalhamento", opcoes_detalhamento, index=1, key="det_comp")
            with c3:
                st.write("")
                gerar_pdf = st.button("⚖️ Comparar Documentos", type="primary", use_container_width=True)

    if gerar_pdf:
        if not checar_api_key():
            pass
        elif not modo_comparar:
            if foco_sel == "Outro" and not foco.strip():
                st.error("Explique o foco da análise no campo 'Outro'.")
            elif not pdf_unico:
                st.error("Envie um arquivo PDF primeiro.")
            else:
                with st.spinner("Lendo o documento e resumindo..."):
                    try:
                        prompt = f"""
                        Você é um assistente de um Assessor de Investimentos no Brasil. Estilo: {estilo}.
                        Leia o documento PDF anexo com foco em: {foco}.
                        Nível de detalhamento exigido: {detalhamento}.
                        Regras:
                        - Baseie-se EXCLUSIVAMENTE no documento enviado, nunca invente taxas ou rentabilidades.
                        - Adapte o tamanho, a profundidade e o vocabulário estritamente ao nível de detalhamento escolhido ({detalhamento}).
                        Retorne EXATAMENTE um JSON válido:
                        {{
                          "resumo_cliente": "Análise do documento adaptada ao nível de detalhamento escolhido (cobrindo como funciona, riscos e para quem faz sentido).",
                          "glossario_alertas": "Lista em tópicos explicando os termos técnicos ou pontos de atenção encontrados no PDF."
                        }}
                        """
                        pdf_part = types.Part.from_bytes(data=pdf_unico.read(), mime_type="application/pdf")
                        dados = chamar_gemini(api_key, [prompt, pdf_part])
                        salvar_no_historico(
                            "Análise de Documentos",
                            f"Leitura: {pdf_unico.name} ({detalhamento.split(' ')[1]})",
                            {
                                "Resumo para o Cliente": dados.get("resumo_cliente", ""),
                                "Glossário & Alertas": dados.get("glossario_alertas", ""),
                            },
                        )

                        col1, col2 = st.columns(2)
                        with col1:
                            with st.container(border=True):
                                st.markdown("#### 💬 Análise do Documento")
                                st.code(dados.get("resumo_cliente", ""), language=None, wrap_lines=True)
                        with col2:
                            with st.container(border=True):
                                st.markdown("#### 🔍 Glossário & Alertas Técnicos")
                                st.code(dados.get("glossario_alertas", ""), language=None, wrap_lines=True)
                    except Exception as e:
                        st.error(f"Erro ao analisar PDF: {e}")
        else:
            if not pdf_a or not pdf_b:
                st.error("Envie os dois arquivos PDF (Documento A e Documento B) para comparar.")
            else:
                with st.spinner("Comparando os dois documentos lado a lado..."):
                    try:
                        criterio = foco_comp.strip() or "Taxas, liquidez, nível de risco, estratégia e perfil ideal"
                        prompt = f"""
                        Você é um assistente de um Assessor de Investimentos no Brasil. Estilo: {estilo}.
                        Compare os dois documentos PDF anexos (o primeiro é o Documento A, o segundo é o Documento B) focando em: {criterio}.
                        Nível de detalhamento exigido: {detalhamento}.
                        Regras:
                        - Use APENAS dados reais dos PDFs; se algum dado não constar, escreva "Não informado no documento".
                        - Adapte a profundidade da tabela e da explicação estritamente ao nível de detalhamento escolhido ({detalhamento}).
                        Retorne EXATAMENTE um JSON válido:
                        {{
                          "tabela_comparativa": "Tabela em Markdown comparando Documento A vs Documento B nos principais critérios.",
                          "resumo_decisao": "Explicação adaptada ao nível de detalhamento escolhido mostrando em qual cenário cada opção faz mais sentido."
                        }}
                        """
                        part_a = types.Part.from_bytes(data=pdf_a.read(), mime_type="application/pdf")
                        part_b = types.Part.from_bytes(data=pdf_b.read(), mime_type="application/pdf")
                        dados = chamar_gemini(api_key, [prompt, part_a, part_b])
                        salvar_no_historico(
                            "Análise de Documentos (Comparador)",
                            f"{pdf_a.name} vs {pdf_b.name}",
                            {
                                "Tabela Comparativa": dados.get("tabela_comparativa", ""),
                                "Explicação": dados.get("resumo_decisao", ""),
                            },
                        )

                        with st.container(border=True):
                            st.markdown("#### ⚖️ Quadro Comparativo")
                            st.markdown(dados.get("tabela_comparativa", ""))
                        with st.container(border=True):
                            st.markdown("#### 💬 Explicação para o Cliente")
                            st.code(dados.get("resumo_decisao", ""), language=None, wrap_lines=True)
                    except Exception as e:
                        st.error(f"Erro ao comparar PDFs: {e}")

# ==============================================================================
# ABA 4: PREPARADOR DE PROSPECÇÃO
# ==============================================================================
elif aba == "Preparador de Prospecção":
    cabecalho_aba(
        "👤",
        "Preparador de Prospecção",
        "Monte um roteiro rápido de perguntas e quebra de objeções antes de atender um novo lead.",
    )

    with st.container(border=True):
        perfil_lead = st.text_area(
            "Descreva o perfil do lead",
            height=100,
            placeholder="Ex: Médico de 42 anos, deixa tudo na poupança e CDB de bancão, tem medo de corretora...",
        )
        objecao = st.text_input(
            "Principal medo ou objeção esperada (opcional)",
            placeholder="Ex: Acha que assessoria tem conflito de interesses ou tem medo de perder dinheiro",
        )
        gerar_prosp = st.button("⚡ Montar Roteiro", type="primary")

    if gerar_prosp:
        if not checar_api_key():
            pass
        elif not perfil_lead.strip():
            st.error("Descreva o perfil do lead primeiro.")
        else:
            with st.spinner("Montando roteiro de prospecção..."):
                try:
                    prompt = f"""
                    Você é um mentor de vendas consultivas para Assessores de Investimentos (AAIs) no Brasil.
                    Lead: {perfil_lead} | Objeção esperada: {objecao or "Não informada"}
                    Retorne EXATAMENTE um JSON válido:
                    {{
                      "perguntas_quebra_gelo": "3 perguntas abertas e inteligentes para descobrir a dor real do cliente.",
                      "respostas_objecoes": "Respostas curtas, elegantes e educativas para as 2 objeções mais prováveis."
                    }}
                    """
                    dados = chamar_gemini(api_key, [prompt])
                    salvar_no_historico(
                        "Preparador de Prospecção",
                        perfil_lead[:50] + "...",
                        {
                            "Perguntas Quebra-Gelo": dados.get("perguntas_quebra_gelo", ""),
                            "Respostas para Objeções": dados.get("respostas_objecoes", ""),
                        },
                    )
                    col1, col2 = st.columns(2)
                    with col1:
                        with st.container(border=True):
                            st.markdown("#### 🎯 Perguntas para Quebrar o Gelo")
                            st.code(dados.get("perguntas_quebra_gelo", ""), language=None, wrap_lines=True)
                    with col2:
                        with st.container(border=True):
                            st.markdown("#### 🛡️ Como Responder Objeções")
                            st.code(dados.get("respostas_objecoes", ""), language=None, wrap_lines=True)
                except Exception as e:
                    st.error(f"Erro ao gerar roteiro: {e}")

# ==============================================================================
# ABA 5: REATIVAÇÃO DE CARTEIRA
# ==============================================================================
elif aba == "Reativação de Carteira":
    cabecalho_aba(
        "🤝",
        "Reativação de Carteira",
        "Crie mensagens curtas e naturais para retomar contato com clientes sumidos sem parecer robô.",
    )

    with st.container(border=True):
        c1, c2 = st.columns(2)
        with c1:
            tempo = st.selectbox("Tempo sem contato", ["1 a 3 meses", "3 a 6 meses", "Mais de 6 meses"])
        with c2:
            gancho = st.text_input(
                "Gancho ou contexto rápido",
                placeholder="Ex: CDB vencendo mês que vem / carteira rendeu acima do CDI",
            )
        gerar_reat = st.button("⚡ Gerar Mensagens", type="primary")

    if gerar_reat:
        if not checar_api_key():
            pass
        elif not gancho.strip():
            st.error("Informe um gancho rápido para a mensagem ficar natural.")
        else:
            with st.spinner("Escrevendo opções de mensagem..."):
                try:
                    prompt = f"""
                    Você é um assistente de um Assessor de Investimentos. Estilo: {estilo}. Assinatura: {assinatura}.
                    Crie 2 mensagens curtas de WhatsApp para reativar um cliente sem contato há {tempo}. Gancho: {gancho}.
                    Retorne EXATAMENTE um JSON válido:
                    {{
                      "opcao_direta": "Mensagem curta, objetiva e cordial.",
                      "opcao_acolhedora": "Mensagem um pouco mais próxima, focada em relacionamento."
                    }}
                    """
                    dados = chamar_gemini(api_key, [prompt])
                    salvar_no_historico(
                        "Reativação de Carteira",
                        f"{tempo} — {gancho[:40]}",
                        {
                            "Opção 1 — Direta": dados.get("opcao_direta", ""),
                            "Opção 2 — Acolhedora": dados.get("opcao_acolhedora", ""),
                        },
                    )
                    col1, col2 = st.columns(2)
                    with col1:
                        with st.container(border=True):
                            st.markdown("#### ⚡ Opção 1 — Direta")
                            st.code(dados.get("opcao_direta", ""), language=None, wrap_lines=True)
                    with col2:
                        with st.container(border=True):
                            st.markdown("#### ☕ Opção 2 — Acolhedora")
                            st.code(dados.get("opcao_acolhedora", ""), language=None, wrap_lines=True)
                except Exception as e:
                    st.error(f"Erro ao gerar mensagens: {e}")

# ==============================================================================
# ABA 6: GERADOR DE POSTS (LINKEDIN / INSTAGRAM)
# ==============================================================================
elif aba == "Gerador de Posts":
    cabecalho_aba(
        "📱",
        "Gerador de Posts",
        "Crie conteúdo educativo para atrair clientes no LinkedIn e Instagram respeitando as regras da CVM.",
    )
    aviso_compliance(
        "Os posts são gerados em tom estritamente educativo, sem promessa de rentabilidade ou recomendação direta de ativos.",
        modo_escuro,
    )

    with st.container(border=True):
        tema_post = st.text_area(
            "Tema, notícia ou dúvida frequente dos seus clientes",
            height=100,
            placeholder="Ex: Por que deixar todo o dinheiro na poupança perde para a inflação / Como funciona a marcação a mercado...",
        )
        c1, c2, c3 = st.columns([2, 2, 1.5])
        with c1:
            rede = st.selectbox("Plataforma", ["LinkedIn (Artigo curto / Post)", "Instagram (Legenda / Carrossel)"])
        with c2:
            publico_post = st.selectbox("Público-alvo", ["Iniciantes / Poupança", "Investidores intermediários", "Empresários / Alta Renda"])
        with c3:
            st.write("")
            gerar_post = st.button("⚡ Criar Post", type="primary", use_container_width=True)

    if gerar_post:
        if not checar_api_key():
            pass
        elif not tema_post.strip():
            st.error("Escreva um tema para o post primeiro.")
        else:
            with st.spinner("Escrevendo conteúdo educativo..."):
                try:
                    prompt = f"""
                    Você é um estrategista de conteúdo para Assessores de Investimentos (AAIs) no Brasil.
                    Estilo: {estilo}. Plataforma: {rede}. Público: {publico_post}. Tema: {tema_post}.
                    Regras CVM obrigatórias: tom 100% educativo, ZERO promessa de retorno garantido, ZERO recomendação direta de compra/venda.
                    Retorne EXATAMENTE um JSON válido:
                    {{
                      "post_pronto": "Texto completo do post com gancho inicial forte, desenvolvimento claro e chamada leve para conversa no final.",
                      "sugestao_visual": "Ideia rápida de imagem, gráfico ou capa de carrossel para acompanhar o post."
                    }}
                    """
                    dados = chamar_gemini(api_key, [prompt])
                    salvar_no_historico(
                        "Gerador de Posts",
                        f"{rede.split(' ')[0]} — {tema_post[:35]}",
                        {
                            "Post Pronto": dados.get("post_pronto", ""),
                            "Ideia Visual": dados.get("sugestao_visual", ""),
                        },
                    )
                    col1, col2 = st.columns([2, 1])
                    with col1:
                        with st.container(border=True):
                            st.markdown("#### ✍️ Post Pronto")
                            st.code(dados.get("post_pronto", ""), language=None, wrap_lines=True)
                    with col2:
                        with st.container(border=True):
                            st.markdown("#### 🎨 Sugestão Visual")
                            st.code(dados.get("sugestao_visual", ""), language=None, wrap_lines=True)
                except Exception as e:
                    st.error(f"Erro ao gerar post: {e}")

# ==============================================================================
# SISTEMA 1: HISTÓRICO DA SESSÃO
# ==============================================================================
elif aba == "Histórico da Sessão":
    cabecalho_aba(
        "🕒",
        "Histórico da Sessão",
        "Tudo o que você gerou hoje fica disponível aqui para copiar de novo. Ao fechar a aba, tudo é apagado por segurança.",
        mostrar_tutorial=False,
    )

    if not st.session_state.historico:
        bg_info = "#1E293B" if modo_escuro else "#EFF6FF"
        borda_info = "#334155" if modo_escuro else "#BFDBFE"
        cor_info = "#E2E8F0" if modo_escuro else "#1E3A8A"
        st.markdown(
            f"""
            <div style="background-color: {bg_info}; border: 1px solid {borda_info}; color: {cor_info}; padding: 14px 16px; border-radius: 10px; font-size: 14px;">
                ℹ️ Nenhum texto gerado nesta sessão ainda. Use qualquer ferramenta do menu esquerdo e ele aparecerá aqui.
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        if st.button("🗑️ Limpar histórico da sessão", type="secondary"):
            st.session_state.historico = []
            st.rerun()

        for idx, item in enumerate(st.session_state.historico):
            with st.expander(f"🕒 {item['hora']}  |  {item['ferramenta']} — {item['resumo']}", expanded=(idx == 0)):
                for titulo_bloco, conteudo_bloco in item["blocos"].items():
                    st.markdown(f"**{titulo_bloco}**")
                    st.code(conteudo_bloco, language=None, wrap_lines=True)

# ==============================================================================
# SISTEMA 2: MEU PERFIL & CONFIGURAÇÕES
# ==============================================================================
elif aba == "Meu Perfil & Configurações":
    cabecalho_aba(
        "⚙️",
        "Meu Perfil & Configurações",
        "Personalize como a IA escreve em seu nome em todas as abas da plataforma.",
        mostrar_tutorial=False,
    )

    with st.container(border=True):
        st.subheader("Identidade & Tom de Voz")
        novo_nome = st.text_input(
            "Seu nome (aparece no perfil e nas mensagens)",
            value=st.session_state.nome_assessor,
            placeholder="Ex: João Paulo",
        )
        novo_estilo = st.selectbox(
            "Estilo de escrita padrão",
            [
                "Equilibrado (profissional e próximo)",
                "Mais formal (corporativo e direto)",
                "Mais acolhedor (próximo e didático)",
            ],
            index=[
                "Equilibrado (profissional e próximo)",
                "Mais formal (corporativo e direto)",
                "Mais acolhedor (próximo e didático)",
            ].index(st.session_state.estilo_escrita),
        )
        nova_assinatura = st.text_input(
            "Assinatura padrão nas mensagens (opcional)",
            value=st.session_state.assinatura_padrao,
            placeholder="Ex: Abraço, João Paulo | Assessor de Investimentos",
        )

        st.divider()
        st.subheader("Conexão com a IA")
        usando_secret = bool(obter_secret_api_key())
        if usando_secret:
            st.markdown("✅ **IA conectada automaticamente pelo servidor.**")
        else:
            nova_chave = st.text_input(
                "Chave da API do Gemini",
                value=st.session_state.api_key,
                type="password",
                help="Gere gratuitamente em aistudio.google.com",
            )

        if st.button("💾 Salvar Configurações", type="primary"):
            st.session_state.nome_assessor = novo_nome
            st.session_state.estilo_escrita = novo_estilo
            st.session_state.assinatura_padrao = nova_assinatura
            if not usando_secret:
                st.session_state.api_key = nova_chave
            st.success("Configurações salvas! Todas as abas já estão usando o seu perfil.")
            st.rerun()

# ==============================================================================
# SISTEMA 3: FEEDBACK & SUPORTE
# ==============================================================================
elif aba == "Feedback & Suporte":
    cabecalho_aba(
        "💬",
        "Feedback & Suporte",
        "Encontrou algum erro ou sentiu falta de alguma ferramenta na sua rotina? Fale direto conosco.",
        mostrar_tutorial=False,
    )

    col_f1, col_f2 = st.columns([2, 1])
    with col_f1:
        with st.container(border=True):
            st.subheader("Enviar Sugestão ou Reportar Erro")
            tipo_fb = st.selectbox("Assunto", ["Sugestão de nova função", "Reportar um problema", "Elogio / Feedback geral"])
            msg_fb = st.text_area("Conte os detalhes", height=120, placeholder="Ex: Gostaria de um campo para...")
            if st.button("📨 Enviar Feedback", type="primary"):
                if not msg_fb.strip():
                    st.error("Escreva sua mensagem antes de enviar.")
                else:
                    st.success("Obrigado! Seu feedback foi registrado (na versão online, conectaremos isso ao seu e-mail/WhatsApp).")

    with col_f2:
        with st.container(border=True):
            st.subheader("Canais Diretos")
            st.markdown(
                """
                - **WhatsApp:** *(coloque seu número aqui antes de publicar)*
                - **E-mail:** *(coloque seu e-mail de suporte)*
                - **Versão:** Beta 1.0
                """
            )
