# 🏡 Predi-Imóvel

## 🚀 Demonstração Direta

Para testar o modelo em tempo real, acesse o link abaixo:

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://predi-imovel.streamlit.app/)

> **Dica:** Se o link acima exibir uma mensagem de "hibernação" (Zzzz), basta clicar em **"Yes, get this app back up!"** e aguardar alguns segundos para o servidor reiniciar.
>
> O [projeto original](https://github.com/LariPelissari/sistema-precificacao-imobiliaria-ia) do qual este é um fork
> tem sua própria demo (preço de venda, dados sintéticos) em
> [sistema-precificacao-imobiliaria.streamlit.app](https://sistema-precificacao-imobiliaria.streamlit.app/).

---

Aplicação web desenvolvida com **Streamlit** e **Machine Learning** para estimar o valor de **aluguel** de imóveis residenciais em grandes cidades brasileiras, a partir de características estruturais do imóvel.

O projeto integra **modelo de gradient boosting treinado com Scikit-learn**, **pré-processamento com Scikit-learn** e uma **interface visual moderna**, realizado para um trabalho para minha Pós-graduação em Inteligência Artificial e Machine Learning.

---

## 🎯 Objetivo do Projeto

Fornecer uma **estimativa automatizada de valor de aluguel imobiliário**, auxiliando corretores, estudantes e entusiastas de ciência de dados a compreenderem como modelos de aprendizado de máquina podem apoiar decisões no mercado imobiliário.

---

## 🌎 Cidades Cobertas

O modelo é treinado com **dados reais** de anúncios de aluguel em 5 grandes cidades brasileiras:

* São Paulo
* Rio de Janeiro
* Belo Horizonte
* Porto Alegre
* Campinas

Para **Curitiba, Fortaleza e Manaus** o app mostra uma **referência de mercado** (área × preço médio
por m² do [Índice FipeZAP](https://downloads.fipe.org.br/indices/fipezap/fipezap-202610-residencial-locacao.pdf),
outubro de 2026). Não é previsão do modelo. Os valores ficam em `referencia_mercado.json` e são
atualizados manualmente.

O campo **Bairro** (opcional) ajusta o valor pela relação entre o preço por m² do bairro e a média da
cidade, usando os 10 bairros em destaque de cada cidade no informe FipeZAP de outubro de 2026
(Campinas não tem essa lista). Os valores ficam em `bairros_fipezap.json`.

> Os anúncios usados no treino são de 2020. O app corrige a previsão pela variação do aluguel de cada
> cidade (FipeZAP, março de 2020 a outubro de 2026), e converte condomínio e IPTU digitados para valores
> de 2020 pelo IPCA antes de consultar o modelo. É uma aproximação. Os fatores ficam em
> `correcao_precos.json` e são atualizados manualmente.

> Não existe hoje uma base pública e gratuita de preços reais de imóveis com granularidade de
> anúncio individual cobrindo outras capitais (Salvador, Recife, Fortaleza, Brasília, Curitiba
> etc.) sem recorrer a raspagem de portais imobiliários — veja [`data/README.md`](data/README.md)
> para detalhes e ideias de próximos passos.

---

## 🧠 Modelo de Machine Learning

* Tipo: **Gradient boosting** (`HistGradientBoostingRegressor`, Scikit-learn), com perda de Poisson
* Regras de coerência: com os demais campos iguais, mais área, quartos, banheiros, vagas,
  condomínio ou IPTU nunca reduzem o valor estimado
* Teste (20% dos anúncios): erro médio de R$ 1.278 e erro mediano de 24%, em preços de 2020.
  A rede neural usada antes ficava em R$ 1.307 e 26%
* Persistência: pipeline completo salvo em `modelo_aluguel.joblib`
* Script de treino: [`train_model.py`](train_model.py) (reprodutível via `python train_model.py`)

---

## 🧾 Variáveis Utilizadas

* Cidade
* Área do imóvel (m²)
* Número de quartos
* Número de banheiros
* Vagas de garagem
* Andar (0 = casa/térreo)
* Condomínio (R$ por mês)
* IPTU (R$ por mês)
* Aceita animais (sim/não)
* Mobiliado (sim/não)

---

## 🖥️ Interface do Sistema

A interface foi construída com **Streamlit**, priorizando clareza visual e usabilidade.

### 📌 Funcionalidades:

* Formulário interativo para entrada de dados
* Validações automáticas
* Botão de cálculo do aluguel estimado
* Exibição do aluguel estimado e do total mensal (aluguel + condomínio + IPTU)
* Faixa provável do aluguel por cidade (metade central dos erros medidos no teste)
* Segunda opinião pelo preço médio por m² do FipeZAP, com aviso quando difere mais de 25% da IA
* Busca de anúncios semelhantes no QuintoAndar e no Chaves na Mão (o app não lê os anúncios)
* Comparativo com a mediana por m² de 3 a 5 anúncios digitados
* Página **Minhas pesquisas**: histórico, base própria de anúncios por bairro e exportação para Excel

Para o histórico ficar salvo no seu computador, crie a pasta `meus_dados/` na raiz do projeto. Sem ela,
os dados duram só enquanto a página estiver aberta.
* Layout responsivo e organizado

---

## 📸 Capturas de Tela

![Tela Inicial](images/tela_inicial.png)

![Resultado](/images/resultado.png)

---

## 🛠️ Tecnologias Utilizadas

* Python 3.12
* Streamlit
* Scikit-learn
* Pandas
* NumPy
* Joblib

---

## 📦 Estrutura do Projeto

```text
📁 predi-imovel
│
├── home.py
├── pages/
│   ├── app_corretor.py
│   └── minhas_pesquisas.py
├── portais.py
├── armazenamento.py
├── train_model.py
├── data/
│   ├── houses_to_rent_v2.csv
│   └── README.md
├── modelo_aluguel.joblib
├── faixas_aluguel.json
├── referencia_mercado.json
├── correcao_precos.json
├── bairros_fipezap.json
├── requirements.txt
├── README.md
└── images/
    ├── tela_inicial.png
    └── resultado.png
```

---

## ▶️ Como Executar Localmente

```bash
git clone https://github.com/leeofernandes1980/predi-imovel.git
cd predi-imovel
pip install -r requirements.txt

# (opcional) treinar o modelo novamente a partir dos dados em data/
python train_model.py

streamlit run home.py
```

A aplicação estará disponível em:

```
http://localhost:8501
```

---

## 🔒 Proteção contra segredos

Em cada clone, uma vez: instale o gitleaks (`winget install --id Gitleaks.Gitleaks`) e rode
`git config core.hooksPath .githooks`. O pre-commit bloqueia commits com segredos, e o CI varre o
histórico a cada push e pull request.

---

## 🎓 Contexto Acadêmico

Projeto desenvolvido como parte dos estudos em **Inteligência Artificial e Machine Learning**, com foco prático em:

* Treinamento de modelos supervisionados
* Pipeline de dados
* Deploy de modelos em aplicações web

O notebook [`Modelo_de_Previsão_de_Imóveis.ipynb`](Modelo_de_Previsão_de_Imóveis.ipynb) documenta a
exploração acadêmica original do projeto (dados sintéticos, previsão de preço de venda). O
pipeline em produção hoje (dados reais, previsão de aluguel, 5 cidades) está em
[`train_model.py`](train_model.py).

---

## 👤 Autoria

Este repositório é um **fork adaptado** do projeto original de **Larissa Pelissari**
(Designer UX/UI e Desenvolvedora de Software), que criou a versão inicial com dados
sintéticos de venda de imóveis:

💻 Upstream original: *https://github.com/LariPelissari/sistema-precificacao-imobiliaria-ia*
🔗 LinkedIn: *https://www.linkedin.com/in/laripelissari/*

A partir dele, **leeofernandes1980** adaptou o projeto para previsão de aluguel com
dados reais em múltiplas grandes cidades brasileiras, com planos de ampliar a cobertura
de cidades ao longo do tempo.

💻 GitHub: *https://github.com/leeofernandes1980*

---

## ⭐ Observação Final

Este projeto pode ser expandido com:

* Previsão por IA em mais cidades, à medida que surjam bases de dados reais e abertas
* Visualização em mapa

Sinta-se à vontade para evoluí-lo 🚀
