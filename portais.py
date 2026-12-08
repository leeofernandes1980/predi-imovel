"""Links de busca de aluguel nos portais. Só montam o endereço: o app não lê os anúncios."""

import re
import unicodedata

UF = {
    "São Paulo": "sp",
    "Rio de Janeiro": "rj",
    "Belo Horizonte": "mg",
    "Porto Alegre": "rs",
    "Campinas": "sp",
    "Curitiba": "pr",
    "Fortaleza": "ce",
    "Manaus": "am",
}


# Bairros que o Chaves na Mão escreve de outro jeito no endereço
BAIRROS_CHAVES_NA_MAO = {
    "Montserrat": "mont-serrat",
    "Cidade Industrial de Curitiba": "cidade-industrial",
}


def _slug(texto: str) -> str:
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", sem_acento.lower()).strip("-")


def links_anuncios(cidade: str, bairro: str | None, quartos: int) -> dict:
    """Retorna {nome do portal: endereço da busca}."""
    uf, cidade_slug = UF[cidade], _slug(cidade)

    local_qa = f"{cidade_slug}-{uf}-brasil"
    local_cnm = f"{uf}-{cidade_slug}"
    if bairro:
        local_qa = f"{_slug(bairro)}-{local_qa}"
        local_cnm = f"{local_cnm}/{BAIRROS_CHAVES_NA_MAO.get(bairro, _slug(bairro))}"

    # Os portais agrupam os imóveis maiores em "4 quartos ou mais"
    quartos = min(quartos, 4)
    # Para 1 quarto, o QuintoAndar só filtra com "quartos" no plural
    sufixo = "quarto" if quartos == 1 else "quartos"

    return {
        "QuintoAndar": f"https://www.quintoandar.com.br/alugar/imovel/{local_qa}/{quartos}-quartos",
        "Chaves na Mão": f"https://www.chavesnamao.com.br/imoveis-para-alugar/{local_cnm}/{quartos}-{sufixo}/",
    }
