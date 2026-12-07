import json

import joblib
import pandas as pd
import streamlit as st
from tensorflow.keras.models import load_model

MODEL_PATH = "modelo_previsao_imoveis_final.keras"
PREPROCESSOR_PATH = "preprocessador_imoveis_final.pkl"
FAIXAS_PATH = "faixas_aluguel.json"
REFERENCIA_PATH = "referencia_mercado.json"
CORRECAO_PATH = "correcao_precos.json"
BAIRROS_PATH = "bairros_fipezap.json"
MEDIA_DA_CIDADE = "Média da cidade"

CIDADES_SUPORTADAS = [
    "São Paulo",
    "Rio de Janeiro",
    "Belo Horizonte",
    "Porto Alegre",
    "Campinas",
]

# --- 1. ARQUIVOS DO MODELO ---
try:
    model = load_model(MODEL_PATH)
    preprocessador = joblib.load(PREPROCESSOR_PATH)
    with open(FAIXAS_PATH, encoding="utf-8") as arquivo:
        faixas = json.load(arquivo)
    with open(REFERENCIA_PATH, encoding="utf-8") as arquivo:
        referencia = json.load(arquivo)
    with open(CORRECAO_PATH, encoding="utf-8") as arquivo:
        correcao = json.load(arquivo)
    with open(BAIRROS_PATH, encoding="utf-8") as arquivo:
        bairros = json.load(arquivo)
except Exception as e:
    st.error(f"Erro ao carregar modelo ou preprocessador: {e}")
    st.stop()


# --- 2. FUNÇÃO DE PREVISÃO ---
def prever_aluguel(dados_entrada: dict) -> float:
    """Prevê o aluguel em preços atuais com um modelo treinado em preços de 2020."""
    # Condomínio e IPTU são digitados em valores de hoje: voltam a 2020 pelo IPCA
    df = pd.DataFrame([dados_entrada])
    df[["hoa", "property_tax"]] = df[["hoa", "property_tax"]] / correcao["fator_ipca"]
    X = preprocessador.transform(df)
    pred = model.predict(X)[0][0]
    return float(pred) * correcao["fator_aluguel"][dados_entrada["city"]]


def formatar_reais(valor: float) -> str:
    """Formata no padrão brasileiro: R$ 2.821,28."""
    texto = f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {texto}"


# --- 3. INTERFACE ---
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
    andar_input = st.number_input(
        "Andar (0 = casa/térreo):", min_value=0, max_value=50, value=0
    )

usa_referencia = cidade_input in referencia["preco_m2"]

if usa_referencia:
    st.warning(
        f"Para {cidade_input} não há previsão por IA. O valor é uma referência de mercado: "
        "área × preço médio por m² da cidade ou do bairro. Quartos, vagas e as demais características não entram na conta."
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
    condominio_input = st.number_input("Condomínio (R$):", 0.0, 6300.0, 500.0)
    iptu_input = st.number_input("IPTU (R$):", 0.0, 3500.0, 100.0)

st.subheader("Características Adicionais")
col4, col5 = st.columns(2)

with col4:
    animal_input = st.radio("Aceita animais?", ["Sim", "Não"], horizontal=True)

with col5:
    mobiliado_input = st.radio("Mobiliado?", ["Sim", "Não"], horizontal=True)

if st.button("CALCULAR ALUGUEL ESTIMADO"):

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
        if quartos_input == 1 and cidade_input != "Porto Alegre":
            st.warning(
                f"Para imóveis de 1 quarto em {cidade_input}, a estimativa tende a ficar abaixo do mercado. "
                "Compare com anúncios da região antes de definir o preço."
            )
        alta = (correcao["fator_aluguel"][cidade_input] - 1) * 100
        st.caption(
            f"O modelo aprendeu com anúncios de 2020. O valor foi corrigido pela alta do aluguel em {cidade_input} "
            f"de {correcao['mes_base']} a {correcao['mes_atual']} (+{alta:.0f}%, "
            f"[FipeZAP]({correcao['fonte_aluguel']})). É uma aproximação, e a faixa acima não inclui o erro dessa correção."
        )
