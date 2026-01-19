import streamlit as st
import pandas as pd
import xml.etree.ElementTree as ET

def extrair_dados_xml(file):
    try:
        tree = ET.parse(file)
        root = tree.getroot()
        dados_lista = []
        
        # Mapeia as tags conforme a imagem enviada
        for licenca in root.findall('.//Licenciamento'):
            registro = {
                "CNPJ": licenca.findtext('Cnpj'),
                "Razão Social": licenca.findtext('RazaoSocial'),
                "Protocolo": licenca.findtext('ProtocoloLicenca'),
                "Órgão": licenca.findtext('Orgao'),
                "Situação": licenca.findtext('SituacaoLicenca'),
                "Município": licenca.findtext('Municipio'),
                "Data Solicitação": licenca.findtext('DataSolicitacaoLicenciamento')
            }
            dados_lista.append(registro)
        return dados_lista
    except Exception as e:
        st.error(f"Erro ao ler o arquivo {file.name}: {e}")
        return []

# Configuração da Página
st.set_page_config(page_title="Análise de Licenciamento", layout="wide")
st.title("📋 Consolidador de Licenciamento")

# Sidebar para Filtros
st.sidebar.header("Filtros")

files = st.file_uploader("Arraste os arquivos XML aqui", type=["xml"], accept_multiple_files=True)

if files:
    todos_registros = []
    for f in files:
        dados = extrair_dados_xml(f)
        todos_registros.extend(dados)
    
    if todos_registros:
        # Cria o DataFrame inicial
        df = pd.DataFrame(todos_registros)

        # 1. Agrupamento por CNPJ
        df_agrupado = df.groupby('CNPJ').agg({
            'Razão Social': 'first',
            'Protocolo': lambda x: ', '.join(filter(None, x.unique())), 
            'Situação': 'last', # Mantém a situação mais recente encontrada
            'Município': 'first',
            'Data Solicitação': 'last'
        }).reset_index()

        # 2. Configuração do Filtro de Situação na Barra Lateral
        situacoes_disponiveis = sorted(df_agrupado['Situação'].unique().tolist())
        filtro_situacao = st.sidebar.multiselect(
            "Filtrar por Situação:",
            options=situacoes_disponiveis,
            default=situacoes_disponiveis # Por padrão, seleciona todas
        )

        # 3. Aplicar o Filtro
        df_filtrado = df_agrupado[df_agrupado['Situação'].isin(filtro_situacao)]

        # Exibição dos resultados
        st.subheader(f"📌 Dados Agrupados ({len(df_filtrado)} registros exibidos)")
        st.dataframe(df_filtrado, use_container_width=True)

        # Botão para exportar o que está filtrado na tela
        csv = df_filtrado.to_csv(index=False).encode('utf-8-sig')
        st.download_button(
            label="📥 Baixar Tabela Filtrada (Excel/CSV)",
            data=csv,
            file_name="analise_licenciamento_filtrada.csv",
            mime="text/csv",
        )
    else:
        st.warning("Nenhum dado encontrado nos arquivos enviados.")