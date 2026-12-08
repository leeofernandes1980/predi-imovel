"""Guarda as pesquisas e os anúncios do usuário.

Se existir a pasta meus_dados/ ao lado deste arquivo, grava em CSV nela (uso no próprio computador).
Sem a pasta (site publicado), os dados ficam só na sessão do navegador e não são compartilhados.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

PASTA = Path(__file__).parent / "meus_dados"

COLUNAS = {
    "pesquisas": [
        "data", "cidade", "bairro", "area", "quartos", "banheiros", "vagas", "condominio", "iptu",
        "estimativa_app", "valor_pelos_anuncios", "qtd_anuncios", "anotacao",
    ],
    "anuncios": ["data", "cidade", "bairro", "quartos", "aluguel", "area"],
}


def grava_em_disco() -> bool:
    return PASTA.is_dir()


def carregar(nome: str) -> pd.DataFrame:
    caminho = PASTA / f"{nome}.csv"
    if grava_em_disco():
        if caminho.exists():
            # Formato que o Excel em português abre direto
            df = pd.read_csv(caminho, sep=";", decimal=",", encoding="utf-8-sig")
            return df.fillna({"bairro": "", "anotacao": ""})
    elif nome in st.session_state:
        return st.session_state[nome].copy()
    return pd.DataFrame(columns=COLUNAS[nome])


def gravar(nome: str, df: pd.DataFrame) -> None:
    df = df.reset_index(drop=True)
    if grava_em_disco():
        df.to_csv(PASTA / f"{nome}.csv", sep=";", decimal=",", index=False, encoding="utf-8-sig")
    else:
        st.session_state[nome] = df


def acrescentar(nome: str, linhas: list) -> None:
    novas = pd.DataFrame(linhas, columns=COLUNAS[nome])
    atual = carregar(nome)
    df = novas if atual.empty else pd.concat([atual, novas], ignore_index=True)
    if nome == "anuncios":
        # O mesmo anúncio salvo de novo não conta duas vezes
        df = df.drop_duplicates(subset=["cidade", "bairro", "quartos", "aluguel", "area"], keep="last")
    gravar(nome, df)
