import json

import joblib
import pandas as pd
import streamlit as st
from tensorflow.keras.models import load_model

MODEL_PATH = "modelo_previsao_imoveis_final.keras"
PREPROCESSOR_PATH = "preprocessador_imoveis_final.pkl"
FAIXAS_PATH = "faixas_aluguel.json"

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
except Exception as e:
    st.error(f"Erro ao carregar modelo ou preprocessador: {e}")
    st.stop()


# --- 2. FUNÇÃO DE PREVISÃO ---
def prever_aluguel(dados_entrada: dict) -> float:
    df = pd.DataFrame([dados_entrada])
    X = preprocessador.transform(df)
    pred = model.predict(X)[0][0]
    return float(pred)


# --- 3. INTERFACE ---
st.set_page_config(page_title="Predi-Imóvel | Calculadora de Aluguel", layout="wide")

st.title("🏡 Predi-Imóvel")
st.subheader("Calculadora de Aluguel")
st.caption(
    "Modelo treinado com anúncios reais de aluguel em 5 grandes cidades brasileiras: "
    "São Paulo, Rio de Janeiro, Belo Horizonte, Porto Alegre e Campinas."
)

with st.sidebar:
    st.header("Localização")
    cidade_input = st.selectbox("Cidade:", CIDADES_SUPORTADAS)
    andar_input = st.number_input(
        "Andar (0 = casa/térreo):", min_value=0, max_value=50, value=0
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

    aluguel = prever_aluguel(dados)
    total_estimado = aluguel + condominio_input + iptu_input

    st.header("💰 Resultado")
    col_a, col_b = st.columns(2)
    col_a.metric("Aluguel Estimado", f"R$ {aluguel:,.2f}")
    col_b.metric("Total Mensal Estimado", f"R$ {total_estimado:,.2f}", help="Aluguel + condomínio + IPTU")

    fator_min, fator_max = faixas[cidade_input]
    st.info(
        f"**Faixa provável do aluguel:** R\\$ {aluguel * fator_min:,.2f} a R\\$ {aluguel * fator_max:,.2f}"
    )
    st.caption(
        f"Nos testes do modelo em {cidade_input}, cerca de metade dos anúncios ficou dentro "
        "desta faixa em relação à estimativa. A outra metade ficou abaixo ou acima."
    )
