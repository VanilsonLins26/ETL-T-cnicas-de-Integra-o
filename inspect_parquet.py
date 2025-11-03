import pandas as pd
import os

FILE_TO_INSPECT = 'prata/favorecidos_clean.parquet'


try:
    print(f"--- Carregando arquivo: {FILE_TO_INSPECT} ---")
    
    if not os.path.exists(FILE_TO_INSPECT):
        raise FileNotFoundError(f"Arquivo não encontrado em '{FILE_TO_INSPECT}'")
        
    df = pd.read_parquet(FILE_TO_INSPECT)
    
    print("\n--- .head(): Amostra dos Dados (pode truncar colunas longas) ---")
    print(df.head())
    
    print("\n--- .info(): Estrutura e Tipos de Dados ---")
    df.info()
    
    if 'UF' in df.columns:
        print("\n--- .value_counts('UF'): 10 Estados com Mais Registros ---")
        print(df['UF'].value_counts().head(10))

    
    print("\n--- 10 Primeiros Logradouros (Texto Completo) ---")
    

    coluna_logradouro = None
    if 'LOGRADOURO_NORMALIZADO' in df.columns:
        coluna_logradouro = 'LOGRADOURO_NORMALIZADO'
    elif 'LOGRADOURO' in df.columns:
        coluna_logradouro = 'LOGRADOURO'
    
    if coluna_logradouro:
        print(f"Mostrando a coluna: '{coluna_logradouro}'\n")
        
        primeiros_10_logradouros = df[coluna_logradouro].head(10).to_list()
        

        for i, logradouro in enumerate(primeiros_10_logradouros):
            print(f"Linha {i+1:02d}: {logradouro}")
            
    else:
        print("Erro: Nenhuma coluna chamada 'LOGRADOURO' ou 'LOGRADOURO_NORMALIZADO' foi encontrada.")
        

except FileNotFoundError:
    print(f"Erro: Arquivo não encontrado em '{FILE_TO_INSPECT}'")
    print("Verifique se o caminho e o nome do arquivo na variável FILE_TO_INSPECT estão corretos.")
except Exception as e:
    print(f"\nOcorreu um erro: {e}")
    print("Certifique-se de ter as bibliotecas 'pandas' e 'pyarrow' instaladas (`pip install pandas pyarrow`).")