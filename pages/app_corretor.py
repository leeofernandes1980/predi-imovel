import json
from datetime import date

import joblib
import pandas as pd
import streamlit as st

import armazenamento
from portais import links_anuncios

MODEL_PATH = "modelo_aluguel.joblib"
FAIXAS_PATH = "faixas_aluguel.json"
REFERENCIA_PATH = "referencia_mercado.json"
CORRECAO_PATH = "correcao_precos.json"
BAIRROS_PATH = "bairros_fipezap.json"
MEDIA_DA_CIDADE = "Média da cidade"
AREA_MAX_COMPACTO = 50
MIN_ANUNCIOS = 3
MAX_ANUNCIOS = 5
# IPTU mensal por m² acima do qual só 5% dos anúncios da base estavam (em valores de hoje)
IPTU_M2_ALTO = {
    "São Paulo": 9.0,
    "Rio de Janeiro": 6.5,
    "Belo Horizonte": 6.2,
    "Porto Alegre": 3.8,
    "Campinas": 3.5,
}

CIDADES_SUPORTADAS = [
    "São Paulo",
    "Rio de Janeiro",
    "Belo Horizonte",
    "Porto Alegre",
    "Campinas",
]

# --- 1. ARQUIVOS DO MODELO ---
@st.cache_resource(show_spinner=False)
def carregar_modelo():
    return joblib.load(MODEL_PATH)


try:
    model = carregar_modelo()
    with open(FAIXAS_PATH, encoding="utf-8") as arquivo:
        faixas = json.load(arquivo)
    with open(REFERENCIA_PATH, encoding="utf-8") as arquivo:
        referencia = json.load(arquivo)
    with open(CORRECAO_PATH, encoding="utf-8") as arquivo:
        correcao = json.load(arquivo)
    with open(BAIRROS_PATH, encoding="utf-8") as arquivo:
        bairros = json.load(arquivo)
except Exception as e:
    st.error(f"Erro ao carregar o modelo ou os dados: {e}")
    st.stop()


# --- 2. FUNÇÃO DE PREVISÃO ---
def prever_aluguel(dados_entrada: dict) -> float:
    """Prevê o aluguel em preços atuais com um modelo treinado em preços de 2020."""
    # Condomínio e IPTU são digitados em valores de hoje: voltam a 2020 pelo IPCA
    df = pd.DataFrame([dados_entrada])
    df[["hoa", "property_tax"]] = df[["hoa", "property_tax"]] / correcao["fator_ipca"]
    pred = model.predict(df)[0]
    return float(pred) * correcao["fator_aluguel"][dados_entrada["city"]]


def formatar_reais(valor: float) -> str:
    """Formata no padrão brasileiro: R$ 2.821,28."""
    texto = f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {texto}"


# --- 3. COMPARAÇÃO COM ANÚNCIOS ---
def comparar_anuncios(area: float, estimativa: float, chave: str):
    """Mostra a mediana por m² dos anúncios digitados ao lado da estimativa."""
    st.subheader("📋 Compare com anúncios reais")
    st.caption(
        f"Digite aluguel e área de {MIN_ANUNCIOS} a {MAX_ANUNCIOS} anúncios parecidos. "
        "Use o valor do aluguel, sem condomínio e IPTU."
    )
    tabela = st.data_editor(
        pd.DataFrame(
            {"Aluguel (R$)": [None] * MAX_ANUNCIOS, "Área (m²)": [None] * MAX_ANUNCIOS},
            index=[f"Anúncio {i}" for i in range(1, MAX_ANUNCIOS + 1)],
            dtype=float,
        ),
        column_config={
            "Aluguel (R$)": st.column_config.NumberColumn(min_value=1.0, format="%.2f"),
            "Área (m²)": st.column_config.NumberColumn(min_value=1.0, format="%.0f"),
        },
        use_container_width=True,
        key=chave,
    )

    validos = tabela.dropna()
    if len(validos) < MIN_ANUNCIOS:
        st.caption(f"Anúncios completos: {len(validos)} de pelo menos {MIN_ANUNCIOS}.")
        return validos, None

    diferentes = validos[(validos["Área (m²)"] < area * 0.6) | (validos["Área (m²)"] > area * 1.4)]
    if len(diferentes):
        st.warning(
            f"{', '.join(diferentes.index)}: área muito diferente de {area:.0f} m². "
            "Apague a linha ou troque por um anúncio mais parecido."
        )

    mediana_m2 = float((validos["Aluguel (R$)"] / validos["Área (m²)"]).median())
    pelos_anuncios = mediana_m2 * area
    diferenca = (estimativa / pelos_anuncios - 1) * 100

    col_a, col_b, col_c = st.columns(3)
    col_a.metric("Mediana por m² dos anúncios", formatar_reais(mediana_m2))
    col_b.metric(f"Pelos anúncios ({area:.0f} m²)", formatar_reais(pelos_anuncios))
    col_c.metric("Estimativa do app", formatar_reais(estimativa))

    if abs(diferenca) < 0.5:
        st.caption("A estimativa do app está igual ao valor pelos anúncios.")
    else:
        st.caption(
            f"A estimativa do app está {abs(diferenca):.0f}% "
            f"{'acima' if diferenca > 0 else 'abaixo'} do valor pelos anúncios "
            f"({len(validos)} informados). Preço anunciado pode ser maior que o fechado em contrato."
        )
    return validos, pelos_anuncios


# --- 4. INTERFACE ---
st.set_page_config(page_title="Predi-Imóvel | Calculadora de Aluguel", layout="wide")

st.title("🏡 Predi-Imóvel")
st.subheader("Calculadora de Aluguel")
st.caption(
    "Previsão por IA: São Paulo, Rio de Janeiro, Belo Horizonte, Porto Alegre e Campinas. "
    "Referência de mercado: Curitiba, Fortaleza e Manaus."
)

with st.sidebar:
    st.header("Localização")
    cidade_input = st.selectbox("Cidade:", CIDADES_SUPORTADAS + list(referencia["preco_m2"]))
    dados_cidade = bairros["cidades"].get(cidade_input)
    bairro_input = st.selectbox(
        "Bairro:",
        [MEDIA_DA_CIDADE] + (list(dados_cidade["bairros"]) if dados_cidade else []),
        help="Só aparecem os bairros em destaque no informe FipeZAP. Para os demais, use a média da cidade.",
    )
    outro_bairro = ""
    if bairro_input == MEDIA_DA_CIDADE:
        outro_bairro = st.text_input(
            "Outro bairro (opcional):",
            help="Usado na busca de anúncios e na sua base. O valor continua sendo o da média da cidade.",
        ).strip()
    andar_input = st.number_input(
        "Andar (0 = casa/térreo):", min_value=0, max_value=50, value=0
    )

usa_referencia = cidade_input in referencia["preco_m2"]

if usa_referencia:
    st.warning(
        f"Para {cidade_input} não há previsão por IA. O valor é uma referência de mercado: "
        "área × preço médio por m² da cidade ou do bairro. Quartos, vagas e as demais características não entram na conta. "
        "Ela pode ficar bem distante dos anúncios do bairro: compare antes de definir o preço."
    )

st.subheader("Dados Estruturais")
col1, col2, col3 = st.columns(3)

with col1:
    area_input = st.number_input("Área m²:", 10.0, 800.0, 70.0)
    quartos_input = st.number_input("Quartos:", 1, 10, 2)

with col2:
    banheiros_input = st.number_input("Banheiros:", 1, 8, 1)
    vagas_input = st.number_input("Vagas Garagem:", 0, 10, 1)

with col3:
    condominio_input = st.number_input("Condomínio (R$ por mês):", 0.0, 6300.0, 500.0)
    iptu_input = st.number_input(
        "IPTU (R$ por mês):", 0.0, 3500.0, 100.0,
        help="Valor mensal. Se você tem o valor do ano, divida por 12.",
    )

st.subheader("Características Adicionais")
col4, col5 = st.columns(2)

with col4:
    animal_input = st.radio("Aceita animais?", ["Sim", "Não"], horizontal=True)

with col5:
    mobiliado_input = st.radio("Mobiliado?", ["Sim", "Não"], horizontal=True)

# Depois do primeiro cálculo, o resultado fica na tela e acompanha as mudanças nos campos
if st.button("CALCULAR ALUGUEL ESTIMADO"):
    st.session_state["calculado"] = True

if st.session_state.get("calculado"):

    dados = {
        "area": area_input,
        "rooms": quartos_input,
        "bathroom": banheiros_input,
        "parking_spaces": vagas_input,
        "floor": andar_input,
        "hoa": condominio_input,
        "property_tax": iptu_input,
        "animal": 1 if animal_input == "Sim" else 0,
        "furniture": 1 if mobiliado_input == "Sim" else 0,
        "city": cidade_input,
    }

    if usa_referencia:
        preco_m2 = referencia["preco_m2"][cidade_input]
        aluguel = area_input * preco_m2
        rotulo = "Aluguel de Referência"
    else:
        aluguel = prever_aluguel(dados)
        rotulo = "Aluguel Estimado"

    # Ajuste de bairro: relação entre o preço por m² do bairro e a média da cidade
    fator_bairro = 1.0
    if bairro_input != MEDIA_DA_CIDADE:
        fator_bairro = dados_cidade["bairros"][bairro_input] / dados_cidade["media_cidade"]
    aluguel *= fator_bairro
    total_estimado = aluguel + condominio_input + iptu_input
    bairro_nome = outro_bairro if bairro_input == MEDIA_DA_CIDADE else bairro_input

    st.header("💰 Resultado")
    col_a, col_b = st.columns(2)
    col_a.metric(rotulo, formatar_reais(aluguel))
    col_b.metric("Total Mensal Estimado", formatar_reais(total_estimado), help="Aluguel + condomínio + IPTU")

    if bairro_input != MEDIA_DA_CIDADE:
        st.caption(
            f"Ajuste de bairro: {bairro_input} tem preço médio por m² {abs(fator_bairro - 1) * 100:.0f}% "
            f"{'acima' if fator_bairro >= 1 else 'abaixo'} da média de {cidade_input} "
            f"([{bairros['fonte']}]({bairros['url']}), {bairros['mes']}). É um ajuste aproximado."
        )

    if usa_referencia:
        st.caption(
            f"Fonte: [{referencia['fonte']}]({referencia['url']}), {referencia['mes']}. "
            f"Preço médio em {cidade_input}: {formatar_reais(preco_m2)}/m².".replace("$", "\\$")
        )
    else:
        fator_min, fator_max = faixas[cidade_input]
        faixa = f"{formatar_reais(aluguel * fator_min)} a {formatar_reais(aluguel * fator_max)}"
        st.info(f"**Faixa provável do aluguel:** {faixa}".replace("$", "\\$"))
        st.caption(
            f"Nos testes do modelo em {cidade_input}, cerca de metade dos anúncios ficou dentro "
            "desta faixa em relação à estimativa. A outra metade ficou abaixo ou acima."
        )
        # Desvio observado em simulações contra a média FipeZAP (Porto Alegre não tem esse recorte)
        if quartos_input == 1 and area_input <= AREA_MAX_COMPACTO and cidade_input != "Porto Alegre":
            st.warning(
                f"Para imóveis compactos de 1 quarto em {cidade_input}, a estimativa tende a ficar abaixo do mercado. "
                "Compare com anúncios da região antes de definir o preço."
            )
        alta = (correcao["fator_aluguel"][cidade_input] - 1) * 100
        st.caption(
            f"O modelo aprendeu com anúncios de 2020. O valor foi corrigido pela alta do aluguel em {cidade_input} "
            f"de {correcao['mes_base']} a {correcao['mes_atual']} (+{alta:.0f}%, "
            f"[FipeZAP]({correcao['fonte_aluguel']})). É uma aproximação, e a faixa acima não inclui o erro dessa correção."
        )

    # Segunda opinião: preço médio por m² do FipeZAP, sem IA
    if not usa_referencia and dados_cidade:
        m2 = dados_cidade["bairros"].get(bairro_input, dados_cidade["media_cidade"])
        pelo_indice = area_input * m2
        st.caption(
            f"Segunda opinião (área × preço médio por m² do FipeZAP): {formatar_reais(pelo_indice)}."
            .replace("$", "\\$")
        )
        if abs(aluguel / pelo_indice - 1) > 0.25:
            st.warning(
                "A estimativa da IA e o FipeZAP diferem mais de 25%. "
                "Neste caso, decida pelos anúncios comparáveis."
            )

    if not usa_referencia and iptu_input > area_input * IPTU_M2_ALTO[cidade_input]:
        st.warning(
            f"IPTU alto para {area_input:.0f} m² em {cidade_input}. Confira se é o valor por mês: "
            "um IPTU alto aumenta bastante a estimativa."
        )

    st.subheader("🔎 Ver anúncios semelhantes")
    links = links_anuncios(cidade_input, bairro_nome or None, quartos_input)
    for coluna, (portal, url) in zip(st.columns(len(links)), links.items()):
        coluna.link_button(f"Buscar no {portal}", url, use_container_width=True)
    st.caption(
        f"A busca usa cidade, bairro e quartos, mas o portal pode listar imóveis diferentes do pedido. "
        f"Considere só os anúncios com {quartos_input} quarto(s) e área perto de {area_input:.0f} m²."
    )

    validos, pelos_anuncios = comparar_anuncios(
        area_input, aluguel, f"anuncios_{cidade_input}_{bairro_nome}_{quartos_input}"
    )

    base = armazenamento.carregar("anuncios")
    base = base[
        (base["cidade"] == cidade_input)
        & (base["bairro"].str.casefold() == bairro_nome.casefold())
        & (base["quartos"] == quartos_input)
    ] if not base.empty else base
    if len(base) >= MIN_ANUNCIOS:
        mediana_base = float((base["aluguel"] / base["area"]).median())
        st.info(
            f"**Sua base** em {bairro_nome or cidade_input}, {quartos_input} quarto(s): {len(base)} anúncios, "
            f"{formatar_reais(mediana_base)}/m², ou {formatar_reais(mediana_base * area_input)} "
            f"para {area_input:.0f} m². Mais antigo: {base['data'].min()}.".replace("$", "\\$")
        )

    st.subheader("💾 Salvar pesquisa")
    anotacao = st.text_input("Anotação (endereço, cliente, link):")
    if st.button("Salvar pesquisa"):
        hoje = date.today().isoformat()
        armazenamento.acrescentar("pesquisas", [{
            "data": hoje, "cidade": cidade_input, "bairro": bairro_nome, "area": area_input,
            "quartos": quartos_input, "banheiros": banheiros_input, "vagas": vagas_input,
            "condominio": condominio_input, "iptu": iptu_input, "estimativa_app": round(aluguel, 2),
            "valor_pelos_anuncios": None if pelos_anuncios is None else round(pelos_anuncios, 2),
            "qtd_anuncios": len(validos), "anotacao": anotacao,
        }])
        if len(validos):
            armazenamento.acrescentar("anuncios", [
                {"data": hoje, "cidade": cidade_input, "bairro": bairro_nome, "quartos": quartos_input,
                 "aluguel": linha["Aluguel (R$)"], "area": linha["Área (m²)"]}
                for _, linha in validos.iterrows()
            ])
        st.success("Pesquisa salva. Veja em \"minhas pesquisas\", no menu ao lado.")
        if not armazenamento.grava_em_disco():
            st.caption("Aqui os dados somem ao fechar a página: baixe o arquivo em \"minhas pesquisas\".")
