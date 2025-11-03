import pandas as pd


PARQUET_FILE = 'ouro/favorecidos_analytics.parquet'

CSV_OUTPUT = 'favorecidos_refined_PARA_EXCEL.csv'

try:
    print(f"Lendo {PARQUET_FILE}...")
    df = pd.read_parquet(PARQUET_FILE)
    
    print(f"Convertendo para {CSV_OUTPUT}...")

    df.to_csv(CSV_OUTPUT, index=False, sep=';', encoding='utf-8-sig')
    
    print(f"Arquivo CSV criado com sucesso: {CSV_OUTPUT}")

except Exception as e:
    print(f"Ocorreu um erro: {e}")