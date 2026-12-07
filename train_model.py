"""
Treina o modelo de previsão de preço de ALUGUEL para 5 grandes cidades brasileiras
(São Paulo, Rio de Janeiro, Belo Horizonte, Porto Alegre e Campinas).

Fonte dos dados: dataset público "Brazilian houses to rent" (10.692 anúncios reais),
salvo em data/houses_to_rent_v2.csv. Veja data/README.md para a proveniência.

Uso:
    python train_model.py

Gera:
    modelo_previsao_imoveis_final.keras
    preprocessador_imoveis_final.pkl
    faixas_aluguel.json
"""
import json

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.metrics import mean_absolute_error, r2_score
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.models import Sequential

CSV_PATH = "data/houses_to_rent_v2.csv"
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

NUM_COLS = ["area", "rooms", "bathroom", "parking_spaces", "floor", "hoa", "property_tax"]
BIN_COLS = ["animal", "furniture"]
CAT_COLS = ["city"]
TARGET_COL = "rent_amount"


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


def construir_preprocessador() -> ColumnTransformer:
    return ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUM_COLS),
            ("bin", "passthrough", BIN_COLS),
            ("city", OneHotEncoder(categories=[CIDADES_SUPORTADAS], drop="first", handle_unknown="ignore"), CAT_COLS),
        ]
    )


def construir_modelo(input_dim: int) -> Sequential:
    model = Sequential(
        [
            Dense(64, activation="relu", input_shape=(input_dim,)),
            Dropout(0.1),
            Dense(32, activation="relu"),
            Dense(1, activation="linear"),
        ]
    )
    model.compile(optimizer="adam", loss="mse", metrics=["mae"])
    return model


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

    preprocessador = construir_preprocessador()
    X_train_proc = preprocessador.fit_transform(X_train)
    X_test_proc = preprocessador.transform(X_test)

    modelo = construir_modelo(input_dim=X_train_proc.shape[1])
    early_stop = EarlyStopping(monitor="val_loss", patience=15, restore_best_weights=True)

    modelo.fit(
        X_train_proc,
        y_train,
        validation_split=0.15,
        epochs=200,
        batch_size=32,
        callbacks=[early_stop],
        verbose=2,
    )

    y_pred = modelo.predict(X_test_proc).flatten()
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    print(f"\nMAE no conjunto de teste: R$ {mae:,.2f}")
    print(f"R² no conjunto de teste: {r2:.3f}")

    modelo.save(MODEL_PATH)
    joblib.dump(preprocessador, PREPROCESSOR_PATH)
    salvar_faixas(calcular_faixas(y_test, y_pred, X_test["city"]))
    print(f"\nModelo salvo em {MODEL_PATH}")
    print(f"Preprocessador salvo em {PREPROCESSOR_PATH}")


if __name__ == "__main__":
    main()
