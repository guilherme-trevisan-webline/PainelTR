import streamlit as st
from docx import Document
from difflib import SequenceMatcher

# =====================================
# Configuração da página
# =====================================
st.set_page_config(
    page_title="Comparador de DOCX",
    layout="wide"
)

st.title("📜 Comparador de Termos de Referência")
st.write(":grey[_Selecione dois arquivos DOCX para comparar as diferenças e descobrir o nível de similaridade_]")

# =====================================
# Leitura do DOCX
# =====================================
@st.cache_data(show_spinner=True)
def ler_docx(uploaded_file):
    doc = Document(uploaded_file)
    paragrafos = []
    for p in doc.paragraphs:
        texto = p.text.strip().lower()
        if texto:
            paragrafos.append(texto)
    return paragrafos


# =====================================
# Similaridade Geral
# =====================================
def calcular_similaridade(lista1, lista2):
    texto1 = "\n".join(lista1)
    texto2 = "\n".join(lista2)
    return SequenceMatcher(None, texto1, texto2).ratio()


# =====================================
# Comparação
# =====================================
def comparar(lista1, lista2):

    matcher = SequenceMatcher(None, lista1, lista2)
    diferencas = []
    iguais = 0
    alterados = 0
    adicionados = 0
    removidos = 0
    
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():

        if tag == "equal":
            iguais += (i2 - i1)
            continue

        if tag == "replace":

            alterados += max(i2 - i1, j2 - j1)

            diferencas.append({
                "tipo": "ALTERADO",
                "antes": lista1[i1:i2],
                "depois": lista2[j1:j2],
                "paragrafo": i1 + 1
            })

        elif tag == "delete":

            removidos += (i2 - i1)

            diferencas.append({
                "tipo": "REMOVIDO",
                "antes": lista1[i1:i2],
                "depois": [],
                "paragrafo": i1 + 1
            })

        elif tag == "insert":

            adicionados += (j2 - j1)

            diferencas.append({
                "tipo": "ADICIONADO",
                "antes": [],
                "depois": lista2[j1:j2],
                "paragrafo": j1 + 1
            })

    return diferencas, iguais, alterados, adicionados, removidos


# =====================================
# Destacar palavras alteradas
# =====================================
def destacar_diferencas(texto1, texto2):

    palavras1 = texto1.split()
    palavras2 = texto2.split()

    matcher = SequenceMatcher(None, palavras1, palavras2)

    html1 = ""
    html2 = ""

    for tag, i1, i2, j1, j2 in matcher.get_opcodes():

        if tag == "equal":

            html1 += " ".join(palavras1[i1:i2]) + " "
            html2 += " ".join(palavras2[j1:j2]) + " "

        elif tag == "replace":

            html1 += f"<span style='background:#ffb3b3'>{' '.join(palavras1[i1:i2])}</span> "
            html2 += f"<span style='background:#b8ffb8'>{' '.join(palavras2[j1:j2])}</span> "

        elif tag == "delete":

            html1 += f"<span style='background:#ffb3b3'>{' '.join(palavras1[i1:i2])}</span> "

        elif tag == "insert":

            html2 += f"<span style='background:#b8ffb8'>{' '.join(palavras2[j1:j2])}</span> "

    return html1, html2


# =====================================
# Upload
# =====================================
col1, col2 = st.columns(2)

with col1:
    arquivo1 = st.file_uploader(
        "**:blue[Documento Original / Termo Webline]**",
        type="docx"
    )

with col2:
    arquivo2 = st.file_uploader(
        "**:green[Documento Novo / Termo da Câmara]**",
        type="docx"
    )

# =====================================
# Comparação
# =====================================
if arquivo1 and arquivo2:
    
    with st.spinner("Comparando documentos..."):

        lista1 = ler_docx(arquivo1)
        lista2 = ler_docx(arquivo2)

        similaridade = calcular_similaridade(lista1, lista2)

        diferencas, iguais, alterados, adicionados, removidos = comparar(
            lista1,
            lista2
        )

    st.toast(":green[✅ Comparação concluída!]")

    if similaridade >= 0.90:
        st.metric("Similaridade de:", f":green[{similaridade*100:.3f}%]")
    elif similaridade >= 0.75 and similaridade < 0.90:
        st.metric("Similaridade de:", f":blue[{similaridade*100:.3f}%]")
    elif similaridade >= 0.50 and similaridade < 0.75:
        st.metric("Similaridade de:", f":orange[{similaridade*100:.3f}%]")
    elif similaridade >= 0.1 and similaridade < 0.5:
        st.metric("Similaridade de:", f":red[{similaridade*100:.3f}%]")

    
    st.progress(similaridade)

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("✅ Iguais", iguais)
    c2.metric("✏️ Alterados", alterados)
    c3.metric("➕ Adicionados", adicionados)
    c4.metric("➖ Removidos", removidos)

    st.divider()

    st.header("Diferenças Encontradas")

    if not diferencas:

        st.success("Nenhuma diferença encontrada.")

    else:

        for indice, diff in enumerate(diferencas, start=1):

            if diff["tipo"] == "ALTERADO":

                with st.expander(f"✏️ Alteração {indice} (Parágrafo {diff['paragrafo']})", expanded=True):

                    for antes, depois in zip(diff["antes"], diff["depois"]):

                        html1, html2 = destacar_diferencas(
                            antes,
                            depois
                        )

                        colA, colB = st.columns(2)

                        with colA:
                            st.markdown("### Antes")
                            st.markdown(html1, unsafe_allow_html=True)

                        with colB:
                            st.markdown("### Depois")
                            st.markdown(html2, unsafe_allow_html=True)

            elif diff["tipo"] == "REMOVIDO":

                with st.expander(f"➖ Removido (Parágrafo {diff['paragrafo']})"):

                    for texto in diff["antes"]:
                        st.error(texto)

            elif diff["tipo"] == "ADICIONADO":

                with st.expander(f"➕ Adicionado (Parágrafo {diff['paragrafo']})"):

                    for texto in diff["depois"]:
                        st.success(texto)