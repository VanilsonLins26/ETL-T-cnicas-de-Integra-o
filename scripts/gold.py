import pandas as pd
import os


OURO_PATH = 'ouro/favorecidos_analytics.parquet'
ANALISE_DIR = 'relatorio'


IGNORE_LIST = ['NAO INFORMADO', 'INVALIDO', '']

def main():
    print(f"Iniciando Script de Análise...")
    print(f"Carregando dados da Camada Ouro: {OURO_PATH}")


    try:
        os.makedirs(ANALISE_DIR, exist_ok=True)
    except Exception as e:
        print(f"Erro ao criar o diretório {ANALISE_DIR}: {e}")
        return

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

    print("\n--- 1. Gerando KPIs Principais ---")
    total_empresas = df['CNPJ_RAIZ'].nunique()
    total_estabelecimentos = df['CNPJ'].nunique()
    

    df_kpi_setor_filtrado = df[~df['SETOR_ECONOMICO_MACRO'].isin(IGNORE_LIST)]
    df_kpi_uf_filtrado = df[~df['UF'].isin(IGNORE_LIST)]


    setor_top_df = df_kpi_setor_filtrado.groupby('SETOR_ECONOMICO_MACRO')['CNPJ_RAIZ'].nunique().sort_values(ascending=False)
    setor_top_nome = setor_top_df.index[0]
    setor_top_valor = setor_top_df.iloc[0]

    uf_top_df = df_kpi_uf_filtrado.groupby('UF')['CNPJ_RAIZ'].nunique().sort_values(ascending=False)
    uf_top_nome = uf_top_df.index[0]
    uf_top_valor = uf_top_df.iloc[0]

    kpi_output_path = os.path.join(ANALISE_DIR, '0_kpis_principais.txt')
    with open(kpi_output_path, 'w', encoding='utf-8') as f:
        f.write("--- KPIs Principais do Relatório ---\n")
        f.write(f"Total de Empresas Únicas (CNPJ Raiz): {total_empresas}\n")
        f.write(f"Total de Estabelecimentos (CNPJ): {total_estabelecimentos}\n")
        f.write(f"Setor com Maior N° de Empresas: {setor_top_nome} ({setor_top_valor} empresas)\n")
        f.write(f"UF com Maior N° de Empresas: {uf_top_nome} ({uf_top_valor} empresas)\n")
    print(f"Resultado salvo em: {kpi_output_path}")



    print("\n--- 2. Gerando Análise: Concentração por Estado ---")
    df_geo_uf = df.groupby('UF')['CNPJ_RAIZ'].nunique().sort_values(ascending=False).reset_index(name='QTD_EMPRESAS_UNICAS')
    print(df_geo_uf.head())

    df_geo_uf.to_csv(os.path.join(ANALISE_DIR, '1_concentracao_por_uf.csv'), index=False, sep=';', encoding='utf-8-sig')
    print(f"Resultado salvo em: {os.path.join(ANALISE_DIR, '1_concentracao_por_uf.csv')}")



    print("\n--- 3. Gerando Análise: Top 10 Municípios ---")
    df_geo_mun = df.groupby('MUNICIPIO')['CNPJ'].nunique().sort_values(ascending=False).head(10).reset_index(name='QTD_ESTABELECIMENTOS')
    print(df_geo_mun)

    df_geo_mun.to_csv(os.path.join(ANALISE_DIR, '2_top_10_municipios.csv'), index=False, sep=';', encoding='utf-8-sig')
    print(f"Resultado salvo em: {os.path.join(ANALISE_DIR, '2_top_10_municipios.csv')}")



    print("\n--- 4. Gerando Análise: Distribuição por Setor Econômico ---")
    df_setor = df.groupby('SETOR_ECONOMICO_MACRO')['CNPJ_RAIZ'].nunique().sort_values(ascending=False).reset_index(name='QTD_EMPRESAS_UNICAS')
    print(df_setor)

    df_setor.to_csv(os.path.join(ANALISE_DIR, '3_distribuicao_por_setor.csv'), index=False, sep=';', encoding='utf-8-sig')
    print(f"Resultado salvo em: {os.path.join(ANALISE_DIR, '3_distribuicao_por_setor.csv')}")


    print("\n--- 5. Gerando Análise: Setores por Região (Tabela Cruzada) ---")
    df_setor_regiao_grouped = df.groupby(['REGIAO_BRASIL', 'SETOR_ECONOMICO_MACRO'])['CNPJ_RAIZ'].nunique().reset_index(name='QTD_EMPRESAS_UNICAS')
    df_pivot_setor_regiao = df_setor_regiao_grouped.pivot(
        index='SETOR_ECONOMICO_MACRO', 
        columns='REGIAO_BRASIL', 
        values='QTD_EMPRESAS_UNICAS'
    ).fillna(0).astype(int)
    print(df_pivot_setor_regiao)

    df_pivot_setor_regiao.to_csv(os.path.join(ANALISE_DIR, '4_setores_por_regiao_pivot.csv'), sep=';', encoding='utf-8-sig')
    print(f"Resultado salvo em: {os.path.join(ANALISE_DIR, '4_setores_por_regiao_pivot.csv')}")



    print("\n--- 6. Gerando Análise: Top 10 Grupos (por N° de Estabelecimentos) ---")
    df_top_grupos = df.groupby(['CNPJ_RAIZ', 'RAZAOSOCIAL'])['CNPJ'].nunique().sort_values(ascending=False).head(10).reset_index(name='QTD_ESTABELECIMENTOS')
    print(df_top_grupos)

    df_top_grupos.to_csv(os.path.join(ANALISE_DIR, '5_top_10_grupos.csv'), index=False, sep=';', encoding='utf-8-sig')
    print(f"Resultado salvo em: {os.path.join(ANALISE_DIR, '5_top_10_grupos.csv')}")



    print("\n--- 7. Gerando Análise: Perfil Matriz vs. Filial ---")
    df_perfil_matriz = df['TIPO_ESTABELECIMENTO'].value_counts().reset_index()
    df_perfil_matriz.columns = ['TIPO_ESTABELECIMENTO', 'QTD_ESTABELECIMENTOS']
    print(df_perfil_matriz)

    df_perfil_matriz.to_csv(os.path.join(ANALISE_DIR, '6_perfil_matriz_filial.csv'), index=False, sep=';', encoding='utf-8-sig')
    print(f"Resultado salvo em: {os.path.join(ANALISE_DIR, '6_perfil_matriz_filial.csv')}")
    
    print("\n--- Script de Análise Corrigido Concluído! ---")
    print(f"Todos os arquivos de análise foram salvos na pasta: '{ANALISE_DIR}'")


if __name__ == "__main__":
    main()