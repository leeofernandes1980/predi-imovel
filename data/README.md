# Dados: Brazilian houses to rent

`houses_to_rent_v2.csv` contém 10.692 anúncios reais de aluguel residencial em 5 grandes
cidades brasileiras: São Paulo, Rio de Janeiro, Belo Horizonte, Porto Alegre e Campinas.

- **Origem**: dataset público "Brazilian houses to rent" (coletado originalmente de portais
  imobiliários brasileiros e publicado no Kaggle por rubenssjr:
  https://www.kaggle.com/datasets/rubenssjr/brasilian-houses-to-rent).
- **Colunas**: cidade, área (m²), quartos, banheiros, vagas de garagem, andar, aceita animal,
  mobiliado, condomínio (R$), aluguel (R$), IPTU (R$), seguro incêndio (R$), total (R$).
- **Uso neste projeto**: prevemos `rent amount (R$)` a partir das características do imóvel.
  As colunas `fire insurance (R$)` e `total (R$)` são excluídas do treinamento por serem
  funções quase determinísticas do valor do aluguel (vazamento de dados).
- **Limpeza aplicada** (ver `train_model.py`): remoção de outliers extremos de digitação
  (ex.: apartamentos com área > 800 m² ou condomínio > R$ 6.300/mês).

Este dataset cobre apenas 5 cidades porque não há, hoje, uma base pública e gratuita de
preços reais de imóveis (venda ou aluguel) com granularidade de anúncio individual cobrindo
outras grandes capitais brasileiras (Salvador, Recife, Fortaleza, Brasília, Curitiba etc.)
sem recorrer a raspagem de portais imobiliários ou dados de prefeituras — o que fica como
próximo passo natural de expansão do projeto.
