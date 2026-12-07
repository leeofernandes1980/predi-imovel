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

O projeto integra **modelo de rede neural treinado com TensorFlow/Keras**, **pré-processamento com Scikit-learn** e uma **interface visual moderna**, realizado para um trabalho para minha Pós-graduação em Inteligência Artificial e Machine Learning.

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

* Tipo: **Rede Neural Artificial (MLP)**
* Framework: **TensorFlow / Keras**
* Arquitetura:

  * Camada Dense (64 neurônios, ReLU)
  * Dropout (10%)
  * Camada Dense (32 neurônios, ReLU)
  * Camada de saída (1 neurônio – valor do aluguel)
* Treinamento: `adam`, `mse`, com `EarlyStopping` monitorando a perda de validação
* Pré-processamento:

  * **StandardScaler** para variáveis numéricas
  * **OneHotEncoder** para a cidade
* Persistência:

  * Modelo salvo em `.keras`
  * Pipeline de pré-processamento salvo em `.pkl`
* Script de treino: [`train_model.py`](train_model.py) (reprodutível via `python train_model.py`)

---

## 🧾 Variáveis Utilizadas

* Cidade
* Área do imóvel (m²)
* Número de quartos
* Número de banheiros
* Vagas de garagem
* Andar (0 = casa/térreo)
* Condomínio (R$)
* IPTU (R$)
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
* Layout responsivo e organizado

---

## 📸 Capturas de Tela

![Tela Inicial](images/tela_inicial.png)

![Resultado](/images/resultado.png)

---

## 🛠️ Tecnologias Utilizadas

* Python 3.9–3.12 (TensorFlow 2.16 não roda em 3.13+)
* Streamlit
* TensorFlow / Keras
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
│   └── app_corretor.py
├── train_model.py
├── data/
│   ├── houses_to_rent_v2.csv
│   └── README.md
├── modelo_previsao_imoveis_final.keras
├── preprocessador_imoveis_final.pkl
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
* Histórico de simulações

Sinta-se à vontade para evoluí-lo 🚀
