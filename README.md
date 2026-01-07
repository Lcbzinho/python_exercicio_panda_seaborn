# Scatter Plot

## Description

This project fetches video game data from the RAWG Video Games Database API and visualizes it using Python.  
The script creates a scatter plot showing the relationship between the number of ratings and the release year of games.

Each point in the chart represents a game, and the game name is displayed next to it.

## Technologies Used

- Python 3
- requests
- pandas
- seaborn
- matplotlib

## Como rodar a análise direto no terminal

1. Instale as dependências: `pip install requests pandas seaborn matplotlib`.
2. Execute o comando abaixo (ajuste o nome do arquivo conforme desejar). Ele baixa o payload da RAWG, cria um resumo por ano usando pandas e salva um scatter plot via seaborn em `terminal_scatter.png`.

```powershell
python -c "import requests,pandas as pd,seaborn as sns,matplotlib.pyplot as plt; sns.set_theme(style='whitegrid'); url='https://api.rawg.io/api/games?key=a8d881fe00b74040a74b8959e7cefc54'; data=requests.get(url,timeout=30).json()['results']; df=pd.DataFrame(data)[['name','released','ratings_count']]; df['released']=pd.to_datetime(df['released'],errors='coerce'); df['year']=df['released'].dt.year; summary=df.groupby('year')['ratings_count'].agg(['count','mean']).dropna(); print(summary); ax=sns.scatterplot(data=df,x='ratings_count',y='year'); plt.title('Avaliacoes x Ano (Terminal)'); plt.tight_layout(); plt.savefig('terminal_scatter.png',dpi=150); print('Grafico salvo em terminal_scatter.png')"
```

Se preferir, abra o REPL com `python` e cole o mesmo bloco de código em múltiplas linhas.

## Como automatizar com o script `ex.py`

O script foi parametrizado para repetir o mesmo fluxo sem precisar digitar todos os comandos manualmente.

```powershell
python ex.py --summary ratings_summary.csv --figure automated_scatter.png --top-labels 12
```

### O que o script faz

1. Envia uma requisição para a API RAWG (padrão em `ex.py`, mas você pode mudar com `--url`).
2. Constrói um DataFrame com `name`, `released` e `ratings_count`.
3. Converte datas para `datetime`, extrai o ano de lançamento e remove registros inválidos.
4. Gera um resumo estatístico (contagem, média e mediana de avaliações por ano) e salva em CSV.
5. Cria um scatter plot com seaborn e destaca os jogos com mais avaliações (parâmetro `--top-labels`).

Os arquivos gerados são impressos no terminal ao final da execução.
