import streamlit as st
import pandas as pd
import xml.etree.ElementTree as ET

def extrair_dados_xml(file):
    try:
        tree = ET.parse(file)
        root = tree.getroot()
        
        dados_lista = []
        
        # O XML possui a raiz <Extracao> e múltiplos blocos <Licenciamento>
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
st.markdown("Suba seus arquivos XML para agrupar os dados por CNPJ automaticamente.")

# Upload de arquivos
files = st.file_uploader("Arraste os arquivos XML aqui", type=["xml"], accept_multiple_files=True)

if files:
    todos_registros = []
    for f in files:
        dados = extrair_dados_xml(f)
        todos_registros.extend(dados)
    
    if todos_registros:
        df = pd.DataFrame(todos_registros)

        # Agrupamento por CNPJ
        # Aqui listamos os protocolos e mantemos a Razão Social
        df_agrupado = df.groupby('CNPJ').agg({
            'Razão Social': 'first',
            'Protocolo': lambda x: ', '.join(x.unique()), # Junta os protocolos se houver mais de um
            'Situação': 'last',
            'Município': 'first'
        }).reset_index()

        st.subheader("📌 Tabela de Verificação Agrupada")
        st.dataframe(df_agrupado, use_container_width=True)

        # Botão para exportar
        csv = df_agrupado.to_csv(index=False).encode('utf-8-sig')
        st.download_button(
            label="Exportar para Excel (CSV)",
            data=csv,
            file_name="analise_consolidada.csv",
            mime="text/csv",
        )
    else:
        st.warning("Nenhum dado encontrado nos arquivos enviados.")