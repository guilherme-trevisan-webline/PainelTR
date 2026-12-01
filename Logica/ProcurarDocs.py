import os, streamlit as st, pandas as pd
from docx import Document
from concurrent.futures import ThreadPoolExecutor

# Caminho base
base_path = r"C:\Webline_arquivos\ANÁLISE DE TERMOS DESCRITIVOS\Termos Descritivos\FINALIZADOS"
path_to_print = ("Termos Descritivos" + str(base_path).split("Termos Descritivos")[1])


def Resultados_DataFrame(): 
    lista = []
    def acha_nome(palavra_chave, string_suja):
        separanome = string_suja.upper()
        if separanome.find(f"{palavra_chave}") != -1:
            nome = separanome.upper().split(f"{palavra_chave}")
            onome = nome[1]
            onome = onome.split("\\")
            orealnome = str(palavra_chave) + str(onome[0])
            orealnome = orealnome.replace("_","")
            return orealnome
        else:
            return None
    for caminho in resultados:
        possibilidades_nomes = ['CM', 'PM', 'PREFEITURA', 'CÂMARA']
        for cada in possibilidades_nomes:
            if acha_nome(cada, caminho):
                nome = acha_nome(cada, caminho)
            else:
                pass
        if not nome:
            nome = os.path.basename(caminho)
            
        ano = str(caminho).split("\\")
        mes = ano[6]
        if mes.find("-") != -1:
            mes = mes.split("-")
            omes = mes[1]
        else: omes = mes
        oano = ano[5]

        if int(oano) == 2026:
            status = "🟢"
        elif int(oano) >= 2025:
            status = "🟡"
        elif int(oano) < 2025:
            status = "🔴"
        data = f"{status} {oano} - {omes}"
        lista.append({
            "Nome do arquivo / Orgão": nome,
            "Época do documento": data,
            "Caminho do arquivo": caminho
        })
    df = pd.DataFrame(lista)
    st.data_editor(
    df,
    use_container_width=True,
    disabled=False,
    column_config={
            "Nome do arquivo / Orgão": st.column_config.TextColumn(
                width="small"
            ),
            "Caminho do arquivo": st.column_config.TextColumn(
                width="large"
            ),
            "Época do documento": st.column_config.TextColumn(
                width="small"
            ),
        },
    )

def Resultados_Write(): 
    contador = 0
    for caminho in resultados:
        contador+=1
        st.write(f'<span style="color: #ac3dff;">{contador}. </span>'+f'<span style="color: #b5b1b1;">{caminho}', unsafe_allow_html=True)


def Resultados_Expander(): 
    for caminho in resultados:
        with st.expander(os.path.basename(caminho)):
            st.write(f'<span style="color: #ac3dff;">{caminho}</span>', unsafe_allow_html=True)




# =========================
# Leitura de arquivos DOCX
# =========================
def ler_texto_docx(caminho_arquivo):
    try:
        doc = Document(caminho_arquivo)
        return "\n".join(paragraph.text for paragraph in doc.paragraphs)
    except Exception as e:
        return ""


# =========================
# Processamento paralelo
# =========================
def processar_arquivo(caminho):
    texto = ler_texto_docx(caminho).lower()
    return caminho, texto


# =========================
# Criar índice (CACHEADO)
# =========================
@st.cache_data(show_spinner=True)
def criar_indice():
    arquivos = []

    for raiz, _, nomes in os.walk(base_path):
        for nome in nomes:
            if nome.startswith("~$") or not nome.lower().endswith(".docx"):
                continue
            arquivos.append(os.path.join(raiz, nome))

    indice = {}

    with ThreadPoolExecutor() as executor:
        resultados = executor.map(processar_arquivo, arquivos)

    for caminho, texto in resultados:
        indice[caminho] = texto

    return indice


# =========================
# Buscar no índice
# =========================
def buscar(indice, termo):
    termo = termo.lower()
    encontrados = []

    for caminho, conteudo in indice.items():
        if termo in conteudo:
            encontrados.append(caminho)

    return encontrados


# =========================
# Interface Streamlit
# =========================
st.set_page_config(page_title="Busca em DOCX", layout="wide")

st.title("Busca de Texto em Arquivos DOCX 🔍")
st.info("💡 Esta versão é otimizada: os arquivos são carregados apenas uma vez :blue[_(A primeira indexação pode demorar dependendo da quantidade de pastas indexadas)_]")

# Criar índice (executa só na primeira vez)
with st.spinner(f'📂 Indexando arquivos da pasta: :violet["{base_path[-30:]}"]'):
    indice = criar_indice()

st.toast(f"✅ :green[{len(indice)} arquivos indexados com sucesso!]")
st.write("")
texto = st.text_area("Digite o texto que deseja buscar:")
st.write("")



col1, col2, col3 = st.columns([1, 1, 1])

with col1:
    buscar_btn = st.button("🔎 Buscar", use_container_width=True)

with col2:
    limpar_btn = st.button("🧹 Limpar cache", use_container_width=True)

with col3:
    modo_resultado = st.selectbox(
        "",
        ["Formato de exibição do resultado...", "Texto", "Tabela", "Menu para Expandir"],
         label_visibility="collapsed"
    )

st.caption(f":orange[{path_to_print}]") # Aqui eu printo o caminho cortado da pasta para não me esquecer


# Limpar cache
if limpar_btn:
    st.cache_data.clear()
    st.warning("Cache limpo! Recarregue a página.")

# Buscar
if buscar_btn or texto:
    if not texto.strip():
        st.error("Você precisa digitar algum texto!")
    else:
        with st.spinner("Buscando..."):
            resultados = buscar(indice, texto)
        if not resultados:
            st.error(f"❌ Trecho não encontrado!")
        if resultados:
            st.success(f"📁 Trecho encontrado em {len(resultados)} de {len(indice)} arquivo(s)")
            match modo_resultado:
                case "Texto":
                   Resultados_Write()
                case "Menu para Expandir":
                   Resultados_Expander()
                case _:
                   Resultados_DataFrame()
