"""
Treina o modelo de previsão de preço de ALUGUEL para 5 grandes cidades brasileiras
(São Paulo, Rio de Janeiro, Belo Horizonte, Porto Alegre e Campinas).

Fonte dos dados: dataset público "Brazilian houses to rent" (10.692 anúncios reais),
salvo em data/houses_to_rent_v2.csv. Veja data/README.md para a proveniência.

Uso:
    python train_model.py

Gera:
    modelo_aluguel.joblib
    faixas_aluguel.json
"""
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OrdinalEncoder

CSV_PATH = "data/houses_to_rent_v2.csv"
MODEL_PATH = "modelo_aluguel.joblib"
FAIXAS_PATH = "faixas_aluguel.json"

CIDADES_SUPORTADAS = [
    "São Paulo",
    "Rio de Janeiro",
    "Belo Horizonte",
    "Porto Alegre",
    "Campinas",
]

NUM_COLS = ["area", "rooms", "bathroom", "parking_spaces", "floor", "hoa", "property_tax"]
BIN_COLS = ["animal", "furniture"]
CAT_COLS = ["city"]
TARGET_COL = "rent_amount"
# Campos em que um valor maior não pode reduzir o aluguel estimado
CRESCENTES = ["area", "rooms", "bathroom", "parking_spaces", "hoa", "property_tax"]


def carregar_dados(path: str = CSV_PATH) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8")
    df = df.rename(
        columns={
            "parking spaces": "parking_spaces",
            "hoa (R$)": "hoa",
            "rent amount (R$)": "rent_amount",
            "property tax (R$)": "property_tax",
            "fire insurance (R$)": "fire_insurance",
            "total (R$)": "total",
        }
    )

    # Casas não têm "andar" (floor == "-"); tratamos como térreo (0)
    df["floor"] = df["floor"].replace("-", 0).astype(int)

    df["animal"] = (df["animal"] == "acept").astype(int)
    df["furniture"] = (df["furniture"] == "furnished").astype(int)

    # Remove outliers extremos de digitação (ex.: área de 46.335 m², condomínio de R$ 1,1 milhão)
    df = df[
        (df["area"] <= 800)
        & (df["hoa"] <= 6300)
        & (df["property_tax"] <= 3500)
        & (df["rent_amount"] <= 15000)
    ].reset_index(drop=True)

    # "fire_insurance" e "total" são funções quase determinísticas do aluguel -> vazamento de dados
    return df[NUM_COLS + BIN_COLS + CAT_COLS + [TARGET_COL]]


def construir_modelo() -> Pipeline:
    """Gradient boosting com regras de coerência.

    Mantidos os demais campos, mais área, quartos, banheiros, vagas, condomínio ou IPTU
    nunca reduzem o valor estimado. A perda precisa ser "suave" (Poisson): com
    absolute_error o scikit-learn não garante essas regras.
    """
    colunas = ColumnTransformer(
        transformers=[("city", OrdinalEncoder(categories=[CIDADES_SUPORTADAS]), CAT_COLS)],
        remainder="passthrough",
    )
    # A ordem na saída é: cidade, depois NUM_COLS e BIN_COLS como vieram na entrada
    ordem = CAT_COLS + NUM_COLS + BIN_COLS
    regressor = HistGradientBoostingRegressor(
        loss="poisson",
        learning_rate=0.03,
        max_iter=600,
        max_leaf_nodes=15,
        min_samples_leaf=30,
        categorical_features=[c in CAT_COLS for c in ordem],
        monotonic_cst=[1 if c in CRESCENTES else 0 for c in ordem],
        early_stopping=False,
        random_state=42,
    )
    return Pipeline([("colunas", colunas), ("boosting", regressor)])


def calcular_faixas(y_real, y_previsto, cidades) -> dict:
    """Faixa central (percentis 25 e 75) da razão aluguel anunciado / previsto, por cidade."""
    razao = np.asarray(y_real) / np.asarray(y_previsto)
    cidades = np.asarray(cidades)
    return {
        cidade: [round(float(q), 3) for q in np.quantile(razao[cidades == cidade], [0.25, 0.75])]
        for cidade in CIDADES_SUPORTADAS
    }


def salvar_faixas(faixas: dict) -> None:
    with open(FAIXAS_PATH, "w", encoding="utf-8") as arquivo:
        json.dump(faixas, arquivo, ensure_ascii=False, indent=2)


def main() -> None:
    df = carregar_dados()
    print(f"Amostras após limpeza: {len(df)}")

    X = df[NUM_COLS + BIN_COLS + CAT_COLS]
    y = df[TARGET_COL].values

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # A ordem das colunas de entrada precisa ser NUM_COLS + BIN_COLS + CAT_COLS
    modelo = construir_modelo()
    modelo.fit(X_train, y_train)

    y_pred = modelo.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    print(f"\nMAE no conjunto de teste: R$ {mae:,.2f}")
    print(f"R² no conjunto de teste: {r2:.3f}")

    joblib.dump(modelo, MODEL_PATH, compress=3)
    salvar_faixas(calcular_faixas(y_test, y_pred, X_test["city"]))
    print(f"\nModelo salvo em {MODEL_PATH}")


if __name__ == "__main__":
    main()
