import streamlit as st
from datetime import datetime, date, timedelta
from collections import Counter
from modules.utils import carregar_json, salvar_json, formatar_data, nota_para_emoji

ARQUIVO_HUMOR = "data/humor_energia.json"


def _carregar_humor() -> list:
    return carregar_json(ARQUIVO_HUMOR, [])


def _dados_periodo(dados: list, inicio: date, fim: date) -> list:
    return [
        d for d in dados
        if inicio.isoformat() <= d.get("data", "") <= fim.isoformat()
    ]


def pagina_relatorios():
    st.title("📊 Relatórios")
    st.markdown("Acompanhe seus padrões de humor, energia e bem-estar ao longo do tempo.")

    aba = st.tabs([
        "📅 Relatório Semanal",
        "📆 Relatório Mensal",
        "🔥 Gatilhos",
        "📈 Tendências",
    ])

    with aba[0]:
        _relatorio_semanal()
    with aba[1]:
        _relatorio_mensal()
    with aba[2]:
        _analise_gatilhos()
    with aba[3]:
        _tendencias()


def _relatorio_semanal():
    st.subheader("📅 Relatório Semanal")

    col1, col2 = st.columns(2)
    with col1:
        semana_ref = st.date_input(
            "Semana de referência (qualquer dia da semana)",
            value=date.today()
        )

    inicio_semana = semana_ref - timedelta(days=semana_ref.weekday())
    fim_semana = inicio_semana + timedelta(days=6)

    st.markdown(f"**Período:** {formatar_data(inicio_semana.isoformat())} a {formatar_data(fim_semana.isoformat())}")

    dados = _carregar_humor()
    periodo = _dados_periodo(dados, inicio_semana, fim_semana)

    if not periodo:
        st.info("Nenhum check-in registrado neste período. Comece a registrar seu humor diariamente!")
        return

    _exibir_resumo_metricas(periodo)
    _exibir_tabela_diaria(periodo, inicio_semana, fim_semana)
    _exibir_habitos_semana(periodo)

    if st.button("📋 Exportar relatório em texto", use_container_width=True):
        texto = _gerar_texto_relatorio(periodo, inicio_semana, fim_semana, "semanal")
        st.text_area("Copie o relatório abaixo:", value=texto, height=400)


def _relatorio_mensal():
    st.subheader("📆 Relatório Mensal")

    col1, col2 = st.columns(2)
    with col1:
        mes = st.selectbox("Mês", list(range(1, 13)), index=date.today().month - 1,
                           format_func=lambda m: ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
                                                   "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"][m-1])
    with col2:
        ano = st.number_input("Ano", 2024, 2030, date.today().year)

    import calendar
    _, ultimo_dia = calendar.monthrange(ano, mes)
    inicio = date(ano, mes, 1)
    fim = date(ano, mes, ultimo_dia)

    dados = _carregar_humor()
    periodo = _dados_periodo(dados, inicio, fim)

    if not periodo:
        st.info("Nenhum check-in registrado neste mês.")
        return

    st.markdown(f"**{len(periodo)} registros** no mês de {['Janeiro','Fevereiro','Março','Abril','Maio','Junho','Julho','Agosto','Setembro','Outubro','Novembro','Dezembro'][mes-1]}/{ano}")

    _exibir_resumo_metricas(periodo)
    _exibir_habitos_semana(periodo)


def _exibir_resumo_metricas(periodo: list):
    if not periodo:
        return

    humor_vals = [d["humor"] for d in periodo if "humor" in d]
    energia_vals = [d["energia"] for d in periodo if "energia" in d]
    estresse_vals = [d["estresse"] for d in periodo if "estresse" in d]
    sono_vals = [d["sono"] for d in periodo if "sono" in d]

    def media(vals):
        return round(sum(vals) / len(vals), 1) if vals else 0

    media_humor = media(humor_vals)
    media_energia = media(energia_vals)
    media_estresse = media(estresse_vals)
    media_sono = media(sono_vals)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric(
        "😊 Humor médio",
        f"{media_humor}/10",
        delta=f"{nota_para_emoji(int(media_humor))}"
    )
    col2.metric(
        "⚡ Energia média",
        f"{media_energia}/10",
        delta=f"{nota_para_emoji(int(media_energia))}"
    )
    col3.metric(
        "😤 Estresse médio",
        f"{media_estresse}/10",
        delta=f"{nota_para_emoji(int(media_estresse), invertido=True)}"
    )
    col4.metric(
        "😴 Sono médio",
        f"{media_sono}h"
    )

    if humor_vals:
        min_humor = min(humor_vals)
        max_humor = max(humor_vals)
        dia_dificil = next((d for d in periodo if d.get("humor") == min_humor), None)
        dia_melhor = next((d for d in periodo if d.get("humor") == max_humor), None)

        col1, col2 = st.columns(2)
        if dia_dificil:
            col1.warning(f"**Dia mais difícil:** {formatar_data(dia_dificil['data'])} — Humor {min_humor}/10")
        if dia_melhor:
            col2.success(f"**Melhor dia:** {formatar_data(dia_melhor['data'])} — Humor {max_humor}/10")


def _exibir_tabela_diaria(periodo: list, inicio: date, fim: date):
    st.markdown("---")
    st.markdown("**Registro por dia:**")

    dias_semana = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sáb", "Dom"]
    atual = inicio
    dados_por_data = {d["data"]: d for d in periodo}

    cols = st.columns(7)
    delta = fim - inicio
    num_dias = delta.days + 1

    for i in range(min(num_dias, 7)):
        dia = inicio + timedelta(days=i)
        dia_str = dia.isoformat()
        dia_semana = dias_semana[dia.weekday()]
        reg = dados_por_data.get(dia_str)

        with cols[i]:
            st.markdown(f"**{dia_semana}**")
            st.markdown(f"*{dia.day}/{dia.month}*")
            if reg:
                humor = reg.get("humor", 0)
                energia = reg.get("energia", 0)
                st.markdown(f"H: {nota_para_emoji(humor)}{humor}")
                st.markdown(f"E: {nota_para_emoji(energia)}{energia}")
            else:
                st.markdown("—")


def _exibir_habitos_semana(periodo: list):
    st.markdown("---")
    st.markdown("**Hábitos do período:**")

    total = len(periodo)
    if total == 0:
        return

    atividade_count = sum(1 for d in periodo if d.get("atividade_fisica"))
    autocuidado_count = sum(1 for d in periodo if d.get("autocuidado"))
    boa_alim = sum(1 for d in periodo if d.get("alimentacao") == "boa")

    col1, col2, col3 = st.columns(3)
    col1.metric("🏃 Atividade física", f"{atividade_count}/{total} dias",
                delta=f"{round(atividade_count/total*100)}%")
    col2.metric("💆 Autocuidado", f"{autocuidado_count}/{total} dias",
                delta=f"{round(autocuidado_count/total*100)}%")
    col3.metric("🍽️ Boa alimentação", f"{boa_alim}/{total} dias",
                delta=f"{round(boa_alim/total*100)}%")

    alim_counts = Counter(d.get("alimentacao", "média") for d in periodo)
    if alim_counts:
        st.markdown("**Alimentação:** " + " | ".join(f"{k}: {v}x" for k, v in alim_counts.items()))


def _analise_gatilhos():
    st.subheader("🔥 Análise de Gatilhos Emocionais")
    st.markdown("Padrões identificados nos seus registros. Use isso para entender melhor suas reações.")

    dados = _carregar_humor()
    gatilhos = [d["gatilho"] for d in dados if d.get("gatilho", "").strip()]

    if not gatilhos:
        st.info("Nenhum gatilho registrado ainda. Registre gatilhos no check-in diário.")
        return

    st.markdown(f"**Total de gatilhos registrados:** {len(gatilhos)}")
    st.markdown("---")
    st.markdown("**Todos os gatilhos registrados:**")
    for i, g in enumerate(reversed(gatilhos[-20:]), 1):
        st.markdown(f"{i}. {g}")

    st.markdown("---")
    st.markdown("**Como você respondeu:**")
    reacoes = [d["como_reagi"] for d in dados if d.get("como_reagi", "").strip()]
    for r in reversed(reacoes[-10:]):
        st.markdown(f"- {r}")

    melhorias = [d["poderia_melhorar"] for d in dados if d.get("poderia_melhorar", "").strip()]
    if melhorias:
        st.markdown("---")
        st.markdown("**Como poderia melhorar (suas próprias reflexões):**")
        for m in reversed(melhorias[-10:]):
            st.success(f"🌱 {m}")


def _tendencias():
    st.subheader("📈 Tendências")

    dados = _carregar_humor()
    if len(dados) < 3:
        st.info("Você precisa de pelo menos 3 check-ins para ver tendências. Continue registrando!")
        return

    ultimos = dados[-30:]

    try:
        import plotly.graph_objects as go

        datas = [d["data"] for d in ultimos]
        humor_vals = [d.get("humor", 0) for d in ultimos]
        energia_vals = [d.get("energia", 0) for d in ultimos]
        estresse_vals = [d.get("estresse", 0) for d in ultimos]

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=datas, y=humor_vals, mode="lines+markers",
                                  name="Humor", line=dict(color="#2196F3", width=2)))
        fig.add_trace(go.Scatter(x=datas, y=energia_vals, mode="lines+markers",
                                  name="Energia", line=dict(color="#4CAF50", width=2)))
        fig.add_trace(go.Scatter(x=datas, y=estresse_vals, mode="lines+markers",
                                  name="Estresse", line=dict(color="#F44336", width=2, dash="dot")))

        fig.update_layout(
            title="Humor, Energia e Estresse ao longo do tempo",
            xaxis_title="Data",
            yaxis_title="Nota (0-10)",
            yaxis=dict(range=[0, 10]),
            legend=dict(orientation="h"),
            height=400,
        )
        st.plotly_chart(fig, use_container_width=True)

    except ImportError:
        st.info("Instale plotly para ver gráficos: `pip install plotly`")
        _exibir_tabela_texto(ultimos)


def _exibir_tabela_texto(dados: list):
    linhas = ["Data         | Humor | Energia | Estresse", "-" * 45]
    for d in dados:
        linhas.append(
            f"{formatar_data(d['data'])} | {d.get('humor','-'):5} | {d.get('energia','-'):7} | {d.get('estresse','-')}"
        )
    st.code("\n".join(linhas))


def _gerar_texto_relatorio(periodo: list, inicio: date, fim: date, tipo: str) -> str:
    if not periodo:
        return "Nenhum dado no período."

    humor_vals = [d.get("humor", 0) for d in periodo]
    energia_vals = [d.get("energia", 0) for d in periodo]
    estresse_vals = [d.get("estresse", 0) for d in periodo]
    sono_vals = [d.get("sono", 0) for d in periodo]

    def media(vals):
        return round(sum(vals) / len(vals), 1) if vals else 0

    linhas = [
        f"RELATÓRIO {tipo.upper()} — VIDAMELHOR",
        f"Período: {formatar_data(inicio.isoformat())} a {formatar_data(fim.isoformat())}",
        f"Registros: {len(periodo)} dias",
        "",
        "MÉTRICAS MÉDIAS:",
        f"  Humor:    {media(humor_vals)}/10",
        f"  Energia:  {media(energia_vals)}/10",
        f"  Estresse: {media(estresse_vals)}/10",
        f"  Sono:     {media(sono_vals)}h",
        "",
        "HÁBITOS:",
        f"  Atividade física: {sum(1 for d in periodo if d.get('atividade_fisica'))}/{len(periodo)} dias",
        f"  Autocuidado:      {sum(1 for d in periodo if d.get('autocuidado'))}/{len(periodo)} dias",
        "",
        "GATILHOS REGISTRADOS:",
    ]
    for d in periodo:
        if d.get("gatilho"):
            linhas.append(f"  - {formatar_data(d['data'])}: {d['gatilho']}")

    linhas += ["", "REFLEXÕES DE MELHORIA:"]
    for d in periodo:
        if d.get("poderia_melhorar"):
            linhas.append(f"  - {formatar_data(d['data'])}: {d['poderia_melhorar']}")

    return "\n".join(linhas)
