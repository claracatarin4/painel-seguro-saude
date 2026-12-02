# 🏥 Painel de Custos de Seguro Saúde

Painel interativo feito em Python com **Streamlit** e **Plotly**, usando o dataset
[Medical Cost Personal](https://www.kaggle.com/datasets/mirichoi0218/insurance) do Kaggle
(1.338 segurados dos EUA: idade, sexo, IMC, filhos, fumante, região e custo anual).

## Como rodar

```bash
pip install -r requirements.txt
streamlit run app.py
```

O navegador abre em `http://localhost:8501`. Mexa nos filtros da barra lateral
e os indicadores e gráficos se atualizam na hora.

## Estrutura

```
painel_seguro/
├── app.py              # o painel (código comentado)
├── requirements.txt    # bibliotecas necessárias
└── dados/
    └── insurance.csv   # o dataset
```

O visual (cores e fontes) fica em `.streamlit/config.toml`.
