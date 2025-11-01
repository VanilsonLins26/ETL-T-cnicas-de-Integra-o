import pandas as pd
import glob
import os

# --- Configuração ---
INPUT_PATH = 'data_input/'
BRONZE_PATH = 'bronze/favorecidos_raw.parquet'
CSV_SEP = ';' 
CSV_ENCODING = 'latin-1' 

def main():
    print("Iniciando Etapa Bronze...")
    try:
        source_file = glob.glob(f"{INPUT_PATH}*.csv")[0]
        print(f"Arquivo de origem encontrado: {source_file}")
    except IndexError:
        print(f"Erro: Nenhum arquivo .csv encontrado em '{INPUT_PATH}'")
        return


    df = pd.read_csv(
        source_file,
        sep=CSV_SEP,
        encoding=CSV_ENCODING,
        dtype=str
    )
    

    df.to_parquet(BRONZE_PATH, index=False)
    
    print(f"Camada Bronze concluída. {len(df)} registros salvos em '{BRONZE_PATH}'")

if __name__ == "__main__":
    main()