import streamlit as st
from datetime import datetime, date, timedelta
import sys
from pathlib import Path

# Garante que o diretório raiz está no path
BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

from modules.utils import carregar_json, frase_do_dia, hoje_iso, formatar_data, nota_para_emoji, calcular_idade
from modules.humor import obter_checkin_hoje, obter_ultimos_dias
from modules.agenda import proximos_eventos
import modules.humor as mod_humor
import modules.agenda as mod_agenda
import modules.criancas as mod_criancas
import modules.casal as mod_casal
import modules.saude as mod_saude
import modules.espiritualidade as mod_esp
import modules.relatorios as mod_rel

st.set_page_config(
    page_title="VidaMelhor — Alexandre",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a3a4a 0%, #0d2233 100%);
    }
    [data-testid="stSidebar"] * { color: #e8f4f8 !important; }
    [data-testid="stSidebar"] .stRadio label { font-size: 0.95rem; }

    .frase-dia {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white !important;
        border-radius: 16px;
        padding: 24px 32px;
        text-align: center;
        font-size: 1.15rem;
        font-style: italic;
        margin: 8px 0 20px 0;
        box-shadow: 0 4px 20px rgba(102,126,234,0.35);
        line-height: 1.6;
    }
    .card-metrica {
        background: white;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.08);
        text-align: center;
    }
    .notif-card {
        background: #f0f7ff;
        border-left: 4px solid #2196F3;
        border-radius: 0 10px 10px 0;
        padding: 12px 16px;
        margin: 6px 0;
    }
    h1 { color: #1a3a4a !important; }
    h2, h3 { color: #1a3a4a !important; }
    .stTabs [data-baseweb="tab"] { font-size: 0.9rem; }
</style>
""", unsafe_allow_html=True)


NOTIFICACOES_DIARIAS = [
    ("07:00", "🌅 Bom dia, Alexandre! Beba água, respire e escolha suas 3 prioridades do dia."),
    ("08:00", "📌 Quais são as 3 coisas mais importantes de hoje?"),
    ("10:30", "😤 Como está seu humor agora? Respire antes de responder no impulso."),
    ("12:00", "🍽️ Almoce com calma. Evite resolver problema sério com fome ou irritação."),
    ("15:30", "🌬️ Você está carregando algo que não é seu? Faça uma pausa de 2 minutos."),
    ("18:30", "👶 Revise escola, atividades, mochila, provas e compromissos das crianças."),
    ("20:30", "🏠 Check-in familiar: o que temos amanhã? Alguém precisa de ajuda?"),
    ("21:30", "📵 Reduza tela, organize amanhã e proteja seu sono."),
    ("22:00", "🌙 O que você carregou hoje que não era seu? O que pode soltar?"),
]

NOTIFICACOES_SEMANAIS = [
    ("Dom 18:00", "🗓️ Planejamento da semana: família, trabalho, crianças, saúde, casal e autocuidado."),
    ("Seg 07:00", "🚀 Semana nova. Não tente resolver tudo. Escolha direção."),
    ("Qua 20:30", "💑 Check do casal: existe algo acumulando que precisa ser conversado com calma?"),
    ("Sex 18:00", "📚 Revisar escola, provas, trabalhos, esportes e agenda das crianças."),
    ("Sáb 09:00", "💆 Momento seu: separe 30-60 minutos para algo que recarrega sua energia."),
]

NOTIFICACOES_MENSAIS = [
    ("Todo dia 1", "📊 Revisão do mês: saúde, exames, finanças, família, casal, lazer e metas pessoais."),
    ("Todo dia 15", "🔋 Check de energia: o que está drenando você este mês?"),
    ("Último domingo", "📅 Planejar próximo mês: feriados, consultas, escola, passeios e descanso."),
]


def main():
    with st.sidebar:
        st.markdown("## 🌱 VidaMelhor")
        st.markdown("*Bem-estar da família Vieira*")
        st.markdown("---")

        pagina = st.radio(
            "menu",
            [
                "🏠  Início",
                "📝  Check-in Diário",
                "📅  Agenda Familiar",
                "👶  Painel das Crianças",
                "💑  Painel do Casal",
                "🏥  Saúde Preventiva",
                "🙏  Espiritualidade",
                "🔔  Notificações",
                "📊  Relatórios",
            ],
            label_visibility="hidden",
        )

        st.markdown("---")
        agora = datetime.now()
        st.markdown(f"📅 **{agora.strftime('%d/%m/%Y')}**")
        st.markdown(f"⏰ {agora.strftime('%H:%M')}")
        st.markdown(f"*{_nome_dia_semana(agora.weekday())}*")

    if pagina == "🏠  Início":
        pagina_inicio()
    elif pagina == "📝  Check-in Diário":
        mod_humor.pagina_checkin()
    elif pagina == "📅  Agenda Familiar":
        mod_agenda.pagina_agenda()
    elif pagina == "👶  Painel das Crianças":
        mod_criancas.pagina_criancas()
    elif pagina == "💑  Painel do Casal":
        mod_casal.pagina_casal()
    elif pagina == "🏥  Saúde Preventiva":
        mod_saude.pagina_saude()
    elif pagina == "🙏  Espiritualidade":
        mod_esp.pagina_espiritualidade()
    elif pagina == "🔔  Notificações":
        pagina_notificacoes()
    elif pagina == "📊  Relatórios":
        mod_rel.pagina_relatorios()


def pagina_inicio():
    hoje = date.today()
    agora = datetime.now()

    st.markdown(f"# 🌱 Olá, Alexandre!")
    st.markdown(f"**{_nome_dia_semana(hoje.weekday())}, {hoje.strftime('%d/%m/%Y')}** — {_saudacao(agora.hour)}")

    # Frase do dia
    frase = frase_do_dia()
    st.markdown(f'<div class="frase-dia">"{frase}"</div>', unsafe_allow_html=True)

    # Check-in de hoje
    checkin_hoje = obter_checkin_hoje()

    col1, col2, col3, col4, col5 = st.columns(5)
    if checkin_hoje:
        humor = checkin_hoje.get("humor", 0)
        energia = checkin_hoje.get("energia", 0)
        estresse = checkin_hoje.get("estresse", 0)
        sono = checkin_hoje.get("sono", 0)
        col1.metric("😊 Humor", f"{humor}/10", delta=nota_para_emoji(humor))
        col2.metric("⚡ Energia", f"{energia}/10", delta=nota_para_emoji(energia))
        col3.metric("😤 Estresse", f"{estresse}/10", delta=nota_para_emoji(estresse, invertido=True))
        col4.metric("😴 Sono", f"{sono}h")
        col5.metric("📝 Check-in", "✅ Feito")
    else:
        col1.metric("😊 Humor", "—")
        col2.metric("⚡ Energia", "—")
        col3.metric("😤 Estresse", "—")
        col4.metric("😴 Sono", "—")
        with col5:
            if st.button("📝 Fazer check-in", use_container_width=True):
                st.session_state["goto"] = "checkin"

    st.markdown("---")

    col_esq, col_dir = st.columns([3, 2])

    with col_esq:
        st.subheader("📅 Próximos compromissos")
        eventos = proximos_eventos(8)
        if eventos:
            for ev in eventos:
                data_fmt = formatar_data(ev.get("data", ""))
                horario = f" {ev.get('horario', '')}" if ev.get("horario") else ""
                titulo = ev.get("titulo", ev.get("tipo", ""))
                pessoa = ev.get("pessoa", "")
                dias_ate = (date.fromisoformat(ev["data"]) - hoje).days
                urgencia = "🔴" if dias_ate <= 1 else "🟡" if dias_ate <= 3 else "🟢"
                st.markdown(f"{urgencia} **{data_fmt}{horario}** — {titulo} *({pessoa})*")
        else:
            st.info("Nenhum compromisso próximo. Adicione na Agenda Familiar.")

        st.markdown("---")
        st.subheader("👶 Crianças — Esta semana")
        _resumo_criancas_home()

    with col_dir:
        st.subheader("💡 Prioridades do dia")
        arq_prio = "data/prioridades_diarias.json"
        prios = carregar_json(arq_prio, {})
        hoje_str = hoje_iso()
        prios_hoje = prios.get(hoje_str, ["", "", ""])

        with st.form("form_prio_home"):
            p1 = st.text_input("1ª prioridade", value=prios_hoje[0] if len(prios_hoje) > 0 else "", placeholder="O mais importante de hoje")
            p2 = st.text_input("2ª prioridade", value=prios_hoje[1] if len(prios_hoje) > 1 else "", placeholder="Segunda prioridade")
            p3 = st.text_input("3ª prioridade", value=prios_hoje[2] if len(prios_hoje) > 2 else "", placeholder="Terceira prioridade")
            if st.form_submit_button("💾 Salvar", use_container_width=True):
                prios[hoje_str] = [p1, p2, p3]
                from modules.utils import salvar_json
                salvar_json(arq_prio, prios)
                st.success("✅ Salvo!")
                st.rerun()

        st.markdown("---")
        st.subheader("💑 Casal")
        _resumo_casal_home()

        st.markdown("---")
        st.subheader("🙏 Espiritualidade")
        _resumo_esp_home()


def _resumo_criancas_home():
    dados_criancas = carregar_json("data/atividades_criancas.json", {"joao": [], "isabela": []})
    hoje = hoje_iso()
    proxima_semana = (date.today() + timedelta(days=7)).isoformat()

    for chave, nome, emoji in [("joao", "João Vitor", "👦"), ("isabela", "Isabela", "👧")]:
        atividades = dados_criancas.get(chave, [])
        proximas = [
            a for a in atividades
            if hoje <= a.get("data", "") <= proxima_semana and not a.get("feito")
        ]
        if proximas:
            for a in proximas[:2]:
                data_fmt = formatar_data(a["data"])
                st.markdown(f"{emoji} **{nome}** — {a.get('descricao', a.get('tipo', ''))} ({data_fmt})")
        else:
            st.markdown(f"{emoji} **{nome}** — Nada pendente nos próximos 7 dias ✅")


def _resumo_casal_home():
    pendencias = carregar_json("data/casal_pendencias.json", [])
    abertas = [p for p in pendencias if not p.get("resolvida")]
    if abertas:
        st.warning(f"💬 {len(abertas)} pendência(s) em aberto")
        for p in abertas[:2]:
            st.markdown(f"- {p['descricao']}")
    else:
        st.success("✅ Nenhuma pendência em aberto")

    momentos = carregar_json("data/momentos_casal.json", [])
    proximos = [m for m in momentos if m.get("planejado") and m.get("data", "") >= hoje_iso()]
    if proximos:
        m = sorted(proximos, key=lambda x: x.get("data", ""))[0]
        st.info(f"💛 Próximo momento: {m['descricao']} ({formatar_data(m['data'])})")


def _resumo_esp_home():
    dados = carregar_json("data/espiritualidade.json", [])
    hoje = hoje_iso()
    gratidao_hoje = next((d for d in dados if d.get("data") == hoje and d.get("tipo") == "gratidao"), None)
    if gratidao_hoje:
        st.success("🙏 Gratidão do dia registrada")
        if gratidao_hoje.get("intencao"):
            st.markdown(f"✨ *{gratidao_hoje['intencao']}*")
    else:
        st.info("🙏 Gratidão do dia não registrada ainda")


def pagina_notificacoes():
    st.title("🔔 Notificações VidaMelhor")
    st.markdown("""
    > Esta é sua central de lembretes. No futuro, estas notificações poderão ser enviadas automaticamente
    > para seu celular, e-mail ou Windows. Por enquanto, use como guia de rotina.
    """)

    aba = st.tabs(["📅 Diárias", "📆 Semanais", "🗓️ Mensais", "⚙️ Configurar"])

    with aba[0]:
        st.subheader("Notificações Diárias")
        for horario, mensagem in NOTIFICACOES_DIARIAS:
            hora_atual = datetime.now().strftime("%H:%M")
            ativa = horario <= hora_atual
            icone = "✅" if ativa else "⏳"
            st.markdown(f"""
            <div class="notif-card">
                <strong>{icone} {horario}</strong><br>
                {mensagem}
            </div>
            """, unsafe_allow_html=True)

    with aba[1]:
        st.subheader("Notificações Semanais")
        for quando, mensagem in NOTIFICACOES_SEMANAIS:
            st.markdown(f"""
            <div class="notif-card" style="border-color: #9C27B0;">
                <strong>🗓️ {quando}</strong><br>
                {mensagem}
            </div>
            """, unsafe_allow_html=True)

    with aba[2]:
        st.subheader("Notificações Mensais")
        for quando, mensagem in NOTIFICACOES_MENSAIS:
            st.markdown(f"""
            <div class="notif-card" style="border-color: #FF5722;">
                <strong>📆 {quando}</strong><br>
                {mensagem}
            </div>
            """, unsafe_allow_html=True)

    with aba[3]:
        st.subheader("⚙️ Configurações de Notificação")
        st.info("""
        **Fase atual:** As notificações são apenas uma referência visual.

        **Próximas fases:**
        - **Fase 3:** Notificações reais no Windows via `plyer` ou `win10toast`
        - **Fase 4:** Integração com WhatsApp via WhatsApp Business API
        - **Fase 4:** Integração com Google Calendar

        Para ativar notificações no Windows agora, você pode usar o **Agendador de Tarefas do Windows**
        com um script Python simples que mostra uma notificação pop-up.
        """)

        st.markdown("---")
        st.subheader("📋 Script de notificação manual")
        st.code("""
# Rode este script separadamente para testar notificações no Windows
# pip install plyer

from plyer import notification
from datetime import datetime

notification.notify(
    title="VidaMelhor 🌱",
    message="Beba água, respire e escolha suas 3 prioridades do dia.",
    app_name="VidaMelhor",
    timeout=10
)
        """, language="python")


def _nome_dia_semana(n: int) -> str:
    return ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira",
            "Sexta-feira", "Sábado", "Domingo"][n]


def _saudacao(hora: int) -> str:
    if hora < 12:
        return "Bom dia! ☀️"
    elif hora < 18:
        return "Boa tarde! 🌤️"
    else:
        return "Boa noite! 🌙"


if __name__ == "__main__":
    main()
