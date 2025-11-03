import pandas as pd
import re
import os  


BRONZE_PATH = 'bronze/favorecidos_raw.parquet'
PRATA_DIR = 'prata'  
PRATA_PATH = os.path.join(PRATA_DIR, 'favorecidos_clean.parquet')



def limpar_e_formatar_cnpj(cnpj):
    """(CORRIGIDO) Limpa o CNPJ e o formata no padrão 00.000.000/0000-00"""
    if pd.isna(cnpj):
        return None

    cnpj_limpo = re.sub(r'[^\d]', '', str(cnpj))
    

    cnpj_padronizado = cnpj_limpo.zfill(14)

    if len(cnpj_padronizado) != 14 or not cnpj_padronizado.isdigit():
        return cnpj 

    return f"{cnpj_padronizado[:2]}.{cnpj_padronizado[2:5]}.{cnpj_padronizado[5:8]}/{cnpj_padronizado[8:12]}-{cnpj_padronizado[12:]}"


def normalizar_logradouro(texto):
    """(CORRIGIDO) Normaliza abreviações de logradouros usando regex com limites de palavra."""
    if pd.isna(texto):
        return None
    
    texto = str(texto).upper() 
    texto = re.sub(r'\bAV\b\.?', 'AVENIDA', texto)
    texto = re.sub(r'\bR\b\.?', 'RUA', texto)
    texto = re.sub(r'\bPCA\b\.?', 'PRAÇA', texto)
    texto = re.sub(r'\bQDA\b\.?', 'QUADRA', texto)
    texto = re.sub(r'\bQD\b\.?', 'QUADRA', texto)
    texto = re.sub(r'\bTV\b\.?', 'TRAVESSA', texto)
    

    return texto.title()


def corrigir_numero(num):
    """Padroniza 'S/N' e 'SN' para 'SEM NUMERO'."""
    if pd.isna(num):
        return None
    
    num_limpo = str(num).strip().upper()
    
    if num_limpo in ["SN", "S/N"]:
        return "SEM NUMERO"
    
    return num_limpo 


def main():
    print("Iniciando Etapa Prata...")


    try:
        os.makedirs(PRATA_DIR, exist_ok=True)
    except Exception as e:
        print(f"Erro ao criar o diretório {PRATA_DIR}: {e}")
        return

    try:
        df = pd.read_parquet(BRONZE_PATH)
        print(f"{len(df)} registros carregados da camada Bronze.")
    except FileNotFoundError:
        print(f"Erro: Arquivo Bronze não encontrado em '{BRONZE_PATH}'")
        return
    except Exception as e:
        print(f"Erro ao ler o arquivo Parquet: {e}")
        return


    

    df["CNPJ"] = df["CNPJ"].apply(limpar_e_formatar_cnpj)


    df["COD_CNAE"] = df["COD_CNAE"].fillna('NAO INFORMADO')
    df["COD_CNAE"] = df["COD_CNAE"].astype(str).str.strip()
    df["COD_CNAE"] = df["COD_CNAE"].replace(r'^[0\.]+$', 'NAO INFORMADO', regex=True)
    df["COD_CNAE"] = df["COD_CNAE"].replace(['', 'NAN', 'NONE', 'NULL', '<NA>'], 'NAO INFORMADO')


    df["LOGRADOURO"] = df["LOGRADOURO"].apply(normalizar_logradouro)

    df["NUMERO"] = df["NUMERO"].apply(corrigir_numero)


    df["NOMEFANTASIA"] = df["NOMEFANTASIA"].fillna('NAO INFORMADO')
    df["NOMEFANTASIA"] = df["NOMEFANTASIA"].astype(str).str.strip().str.upper()
    df["NOMEFANTASIA"] = df["NOMEFANTASIA"].replace(['', 'NAN', 'NONE', 'NULL', '<NA>'], 'NAO INFORMADO')

    df["COMPLEMENTO"] = df["COMPLEMENTO"].fillna('SEM COMPLEMENTO')
    df["COMPLEMENTO"] = df["COMPLEMENTO"].astype(str).str.strip().str.upper()
    df["COMPLEMENTO"] = df["COMPLEMENTO"].replace(['', 'NAN', 'NONE', 'NULL', '<NA>'], 'SEM COMPLEMENTO')


    df["BAIRRO"] = df["BAIRRO"].fillna('NAO INFORMADO')
    df["BAIRRO"] = df["BAIRRO"].astype(str).str.strip().str.upper()
    df["BAIRRO"] = df["BAIRRO"].replace(['', 'NAN', 'NONE', 'NULL', '<NA>'], 'NAO INFORMADO')

    df.to_parquet(PRATA_PATH, index=False)
    print(f"\nCamada Prata concluída. {len(df)} registros salvos em '{PRATA_PATH}'")

    print("\n--- Verificação das Transformações (Amostra) ---")
    print("\nContagem de 'COMPLEMENTO':")
    print(df['COMPLEMENTO'].value_counts().head(5))
    
    print("\nContagem de 'COD_CNAE':")
    print(df['COD_CNAE'].value_counts().head(5))
    
    print("\nContagem de 'BAIRRO':")
    print(df['BAIRRO'].value_counts().head(5))


if __name__ == "__main__":
    main()