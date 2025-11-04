import pandas as pd
import os

# --- Configuração dos Caminhos ---
OURO_PATH = 'ouro/favorecidos_analytics.parquet'
ANALISE_DIR = 'relatorio'  # Pasta de saída que você definiu

# --- CORREÇÃO: Lista de valores a ignorar nos KPIs e análises ---
IGNORE_LIST = ['NAO INFORMADO', 'INVALIDO', '']

def main():
    print(f"Iniciando Script de Análise...")
    print(f"Carregando dados da Camada Ouro: {OURO_PATH}")

    # Garante que o diretório de saída 'relatorio/' exista
    try:
        os.makedirs(ANALISE_DIR, exist_ok=True)
    except Exception as e:
        print(f"Erro ao criar o diretório {ANALISE_DIR}: {e}")
        return

    # Carrega os dados da camada Ouro
    try:
        df = pd.read_parquet(OURO_PATH)
        print(f"{len(df)} registros carregados da camada Ouro.")
    except FileNotFoundError:
        print(f"Erro: Arquivo Ouro não encontrado em '{OURO_PATH}'")
        print("Certifique-se de que o script Ouro foi executado com sucesso primeiro.")
        return
    except Exception as e:
        print(f"Erro ao ler o arquivo Parquet: {e}")
        return

    # --- 1. Gerando KPIs Principais ---
    print("\n--- 1. Gerando KPIs Principais ---")
    total_empresas = df['CNPJ_RAIZ'].nunique()
    total_estabelecimentos = df['CNPJ'].nunique()

    # --- CORREÇÃO: Filtra o DataFrame ANTES de calcular os KPIs de TOP ---
    df_kpi_setor_filtrado = df[~df['SETOR_ECONOMICO_MACRO'].isin(IGNORE_LIST)]
    df_kpi_uf_filtrado = df[~df['UF'].isin(IGNORE_LIST)]

    # Encontra o Setor com mais empresas únicas (ignorando a lista)
    setor_top_df = df_kpi_setor_filtrado.groupby('SETOR_ECONOMICO_MACRO')['CNPJ_RAIZ'].nunique().sort_values(ascending=False)
    setor_top_nome = setor_top_df.index[0]
    setor_top_valor = setor_top_df.iloc[0]

    # Encontra a UF com mais empresas únicas (ignorando a lista)
    uf_top_df = df_kpi_uf_filtrado.groupby('UF')['CNPJ_RAIZ'].nunique().sort_values(ascending=False)
    uf_top_nome = uf_top_df.index[0]
    uf_top_valor = uf_top_df.iloc[0]

    # Salva o .txt (como no original)
    kpi_output_path_txt = os.path.join(ANALISE_DIR, '0_kpis_principais.txt')
    with open(kpi_output_path_txt, 'w', encoding='utf-8') as f:
        f.write("--- KPIs Principais do Relatório ---\n")
        f.write(f"Total de Empresas Únicas (CNPJ Raiz): {total_empresas}\n")
        f.write(f"Total de Estabelecimentos (CNPJ): {total_estabelecimentos}\n")
        f.write(f"Setor com Maior N° de Empresas: {setor_top_nome} ({setor_top_valor} empresas)\n")
        f.write(f"UF com Maior N° de Empresas: {uf_top_nome} ({uf_top_valor} empresas)\n")
    print(f"Arquivo .txt salvo em: {kpi_output_path_txt}")

    # --- NOVO: Salva os KPIs em .csv ---
    kpi_data = {
        'Metrica': [
            'Total de Empresas Únicas (CNPJ Raiz)',
            'Total de Estabelecimentos (CNPJ)',
            'Setor com Maior N° de Empresas',
            'UF com Maior N° de Empresas'
        ],
        'Valor': [
            total_empresas,
            total_estabelecimentos,
            f"{setor_top_nome} ({setor_top_valor} empresas)",
            f"{uf_top_nome} ({uf_top_valor} empresas)"
        ]
    }
    kpi_df = pd.DataFrame(kpi_data)
    kpi_output_path_csv = os.path.join(ANALISE_DIR, '0_kpis_principais.csv')
    # --- CORREÇÃO: Adicionado sep=';' e encoding='utf-8-sig' ---
    kpi_df.to_csv(kpi_output_path_csv, index=False, sep=';', encoding='utf-8-sig')
    print(f"Arquivo .csv salvo em: {kpi_output_path_csv}")


    # --- 2. Gerando Análise: Concentração por Estado ---
    print("\n--- 2. Gerando Análise: Concentração por Estado ---")
    df_geo_uf = df.groupby('UF')['CNPJ_RAIZ'].nunique().sort_values(ascending=False).reset_index(name='QTD_EMPRESAS_UNICAS')
    print(df_geo_uf.head())
    # --- CORREÇÃO: Adicionado sep=';' e encoding='utf-8-sig' ---
    df_geo_uf.to_csv(os.path.join(ANALISE_DIR, '1_concentracao_por_uf.csv'), index=False, sep=';', encoding='utf-8-sig')
    print(f"Resultado salvo em: {os.path.join(ANALISE_DIR, '1_concentracao_por_uf.csv')}")


    # --- 3. Gerando Análise: Top 10 Municípios ---
    print("\n--- 3. Gerando Análise: Top 10 Municípios ---")
    df_geo_mun = df.groupby('MUNICIPIO')['CNPJ'].nunique().sort_values(ascending=False).head(10).reset_index(name='QTD_ESTABELECIMENTOS')
    print(df_geo_mun)
    # --- CORREÇÃO: Adicionado sep=';' e encoding='utf-8-sig' ---
    df_geo_mun.to_csv(os.path.join(ANALISE_DIR, '2_top_10_municipios.csv'), index=False, sep=';', encoding='utf-8-sig')
    print(f"Resultado salvo em: {os.path.join(ANALISE_DIR, '2_top_10_municipios.csv')}")


    # --- 4. Gerando Análise: Distribuição por Setor Econômico ---
    print("\n--- 4. Gerando Análise: Distribuição por Setor Econômico ---")
    df_setor = df.groupby('SETOR_ECONOMICO_MACRO')['CNPJ_RAIZ'].nunique().sort_values(ascending=False).reset_index(name='QTD_EMPRESAS_UNICAS')
    print(df_setor)
    # --- CORREÇÃO: Adicionado sep=';' e encoding='utf-8-sig' ---
    df_setor.to_csv(os.path.join(ANALISE_DIR, '3_distribuicao_por_setor.csv'), index=False, sep=';', encoding='utf-8-sig')
    print(f"Resultado salvo em: {os.path.join(ANALISE_DIR, '3_distribuicao_por_setor.csv')}")


    # --- 5. Gerando Análise: Setores por Região (Tabela Cruzada) ---
    print("\n--- 5. Gerando Análise: Setores por Região (Tabela Cruzada) ---")
    df_setor_regiao_grouped = df.groupby(['REGIAO_BRASIL', 'SETOR_ECONOMICO_MACRO'])['CNPJ_RAIZ'].nunique().reset_index(name='QTD_EMPRESAS_UNICAS')
    df_pivot_setor_regiao = df_setor_regiao_grouped.pivot(
        index='SETOR_ECONOMICO_MACRO', 
        columns='REGIAO_BRASIL', 
        values='QTD_EMPRESAS_UNICAS'
    ).fillna(0).astype(int)
    print(df_pivot_setor_regiao)
    # --- CORREÇÃO: Adicionado sep=';' e encoding='utf-8-sig' ---
    df_pivot_setor_regiao.to_csv(os.path.join(ANALISE_DIR, '4_setores_por_regiao_pivot.csv'), sep=';', encoding='utf-8-sig')
    print(f"Resultado salvo em: {os.path.join(ANALISE_DIR, '4_setores_por_regiao_pivot.csv')}")


    # --- 6. Gerando Análise: Top 10 Grupos (por N° de Estabelecimentos) ---
    print("\n--- 6. Gerando Análise: Top 10 Grupos (por N° de Estabelecimentos) ---")
    df_top_grupos = df.groupby(['CNPJ_RAIZ', 'RAZAOSOCIAL'])['CNPJ'].nunique().sort_values(ascending=False).head(10).reset_index(name='QTD_ESTABELECIMENTOS')
    print(df_top_grupos)
    # --- CORREÇÃO: Adicionado sep=';' e encoding='utf-8-sig' ---
    df_top_grupos.to_csv(os.path.join(ANALISE_DIR, '5_top_10_grupos.csv'), index=False, sep=';', encoding='utf-8-sig')
    print(f"Resultado salvo em: {os.path.join(ANALISE_DIR, '5_top_10_grupos.csv')}")


    # --- 7. Gerando Análise: Perfil Matriz vs. Filial ---
    print("\n--- 7. Gerando Análise: Perfil Matriz vs. Filial ---")
    df_perfil_matriz = df['TIPO_ESTABELECIMENTO'].value_counts().reset_index()
    df_perfil_matriz.columns = ['TIPO_ESTABELECIMENTO', 'QTD_ESTABELECIMENTOS']
    print(df_perfil_matriz)
    # --- CORREÇÃO: Adicionado sep=';' e encoding='utf-8-sig' ---
    df_perfil_matriz.to_csv(os.path.join(ANALISE_DIR, '6_perfil_matriz_filial.csv'), index=False, sep=';', encoding='utf-8-sig')
    print(f"Resultado salvo em: {os.path.join(ANALISE_DIR, '6_perfil_matriz_filial.csv')}")
    
    print("\n--- Script de Análise Concluído! ---")
    print(f"Todos os arquivos de análise foram salvos na pasta: '{ANALISE_DIR}'")


# Ponto de entrada do script
if __name__ == "__main__":
    main()