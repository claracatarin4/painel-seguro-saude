# Painel de custos de seguro saúde

Painel interativo em Python que explora quanto custa o seguro saúde nos Estados Unidos e o que mais pesa nesse valor. Os filtros da barra lateral (idade, IMC, fumante, sexo, região e número de filhos) atualizam na hora os indicadores, os gráficos e até a manchete do topo.

![Painel de custos de seguro saúde](screenshot.png)

## Principais descobertas

- **Fumar é o fator que mais encarece o seguro.** Fumantes pagam, em média, cerca de 3,8 vezes mais que não fumantes (US$ 32.050 contra US$ 8.434 por ano).
- **O custo sobe com a idade** em todos os grupos, formando três patamares bem visíveis no gráfico de dispersão.
- **A obesidade agrava muito o custo de quem fuma.** Entre não fumantes, o efeito do IMC é pequeno.
- **A região faz pouca diferença** no valor cobrado.

## Tecnologias

- **Python**
- **Streamlit**: interface web e filtros interativos
- **Plotly**: gráficos interativos (zoom e detalhes ao passar o mouse)
- **pandas**: leitura e tratamento dos dados

## Como rodar

```bash
git clone https://github.com/claracatarin4/painel-seguro-saude.git
cd painel-seguro-saude

python3 -m venv .venv
source .venv/bin/activate        # no Windows: .venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

O painel abre no navegador em `http://localhost:8501`.

## Estrutura

```
painel-seguro-saude/
├── app.py                  # código do painel, comentado
├── insurance.csv           # dataset
├── requirements.txt        # bibliotecas necessárias
├── screenshot.png          # imagem usada neste README
└── .streamlit/config.toml  # cores e fontes do painel
```

## Dados

[Medical Cost Personal Datasets](https://www.kaggle.com/datasets/mirichoi0218/insurance), disponível no Kaggle. São 1.338 segurados, com idade, sexo, IMC, número de filhos, se fuma, região dos EUA e custo anual cobrado pelo seguro, em dólares.

## Autora

Clara Catarina · [GitHub](https://github.com/claracatarin4)
