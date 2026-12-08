import streamlit as st

import armazenamento

st.set_page_config(page_title="Predi-Imóvel | Minhas pesquisas", layout="wide")
st.title("🗂️ Minhas pesquisas")

if armazenamento.grava_em_disco():
    st.caption(f"Salvo neste computador, na pasta {armazenamento.PASTA.name}.")
else:
    st.warning("Aqui os dados somem ao fechar a página. Baixe o arquivo antes de sair.")


def mostrar(nome: str, titulo: str):
    st.subheader(titulo)
    df = armazenamento.carregar(nome)
    if df.empty:
        st.info("Nada salvo ainda.")
        return

    cidades = st.multiselect("Filtrar por cidade:", sorted(df["cidade"].unique()), key=f"filtro_{nome}")
    visivel = df[df["cidade"].isin(cidades)] if cidades else df
    visivel = visivel.iloc[::-1]  # mais recentes primeiro

    editado = st.data_editor(
        visivel.assign(excluir=False),
        column_config={"excluir": st.column_config.CheckboxColumn("Excluir")},
        disabled=list(df.columns),
        hide_index=True,
        use_container_width=True,
        key=f"tabela_{nome}_{len(df)}_{'-'.join(cidades)}",
    )

    col_a, col_b = st.columns(2)
    marcados = editado.index[editado["excluir"]]
    if col_a.button(f"Excluir marcados ({len(marcados)})", disabled=len(marcados) == 0, key=f"excluir_{nome}"):
        armazenamento.gravar(nome, df.drop(marcados))
        st.rerun()
    col_b.download_button(
        "Baixar para Excel (CSV)",
        visivel.to_csv(sep=";", decimal=",", index=False).encode("utf-8-sig"),
        file_name=f"{nome}.csv",
        mime="text/csv",
        key=f"baixar_{nome}",
    )


mostrar("pesquisas", "Pesquisas salvas")
mostrar("anuncios", "Sua base de anúncios")
