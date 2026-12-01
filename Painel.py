
import subprocess
import time
import os
import re

from datetime import datetime
from pathlib import Path
from colorama import Fore, init

init(autoreset=True)

BASE_DIR = Path(__file__).resolve().parent
CAMINHO_TERMOS = Path(
    r"C:\Webline_arquivos\ANÁLISE DE TERMOS DESCRITIVOS\Termos Descritivos\EM ANDAMENTO"
)

LINK_CONVERSOR = "https://www.ilovepdf.com/pt/pdf_para_word"

PROGRAMAS = {
    "1": ("CompararDocs.py", "8502"),
    "2": ("ProcurarDocs.py", "8501")
}


def alterar_cor(texto, cor, claro="sim"):
    if not texto:
        return ""

    nome_cor = cor.upper()

    if claro.strip().lower() == "sim":
        nome_cor = f"LIGHT{nome_cor}_EX"

    return getattr(Fore, nome_cor, Fore.WHITE) + str(texto)


atc = alterar_cor


def Pause():
    input(Fore.LIGHTBLACK_EX + "\n Pressione ENTER para continuar...\n")


def cls():
    os.system("cls" if os.name == "nt" else "clear")


def esperar(tempo):
    time.sleep(float(tempo))


def abrir_pasta(caminho):
    try:
        caminho = Path(caminho)

        if not caminho.exists():
            print(atc("\n A pasta informada não existe!", "RED"))
            return False

        subprocess.Popen(["explorer", str(caminho)])
        return True

    except OSError as erro:
        print(atc(f"\n Erro ao abrir a pasta: {erro}", "RED"))
        return False


def copiar_area_transferencia(texto):
    try:
        subprocess.run(
            ["clip"],
            input=str(texto),
            text=True,
            check=True
        )
        return True

    except (OSError, subprocess.SubprocessError) as erro:
        print(atc(f"\n Não foi possível copiar o caminho: {erro}", "RED"))
        return False


def RodarPrograma(programa, porta):
    caminho_programa = BASE_DIR / "Logica" / programa

    if not caminho_programa.is_file():
        print(atc(f"\n Programa não encontrado: {caminho_programa}", "RED"))
        return

    try:
        subprocess.Popen(
            [
                "python", "-m", "streamlit", "run",
                str(caminho_programa),
                "--server.headless", "true",
                "--server.port", str(porta)
            ],
            cwd=str(BASE_DIR)
        )

        print(Fore.LIGHTBLUE_EX + "\n" + "-" * 29 + f" Iniciando {programa} ! " + "-" * 29)
        esperar(1.6)

        subprocess.Popen([
            "cmd", "/c", "start", "chrome",
            f"http://localhost:{porta}"
        ])

    except OSError as erro:
        print(atc(f"\n Erro ao iniciar o programa: {erro}", "RED"))


def identificar_instituicao(nome):
    nome = re.sub(r"\s+", " ", nome.strip()).upper().replace(".", "")

    correspondencia = re.match(r"^(CM|PF)\s*(.+)$", nome)

    if not correspondencia:
        return None

    sigla, municipio = correspondencia.groups()
    municipio = municipio.strip()

    if not municipio:
        return None

    if sigla == "CM":
        return f"CÂMARA MUNICIPAL DE {municipio}"

    return f"PREFEITURA MUNICIPAL DE {municipio}"


def validar_nome_pasta(nome):
    caracteres_invalidos = r'[<>:"/\\|?*\x00-\x1f]'

    return (
        not re.search(caracteres_invalidos, nome)
        and not nome.endswith((".", " "))
    )


def validar_prazo(prazo):
    for formato in ("%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y"):
        try:
            data = datetime.strptime(prazo.strip(), formato)
            return data.strftime("%d-%m-%Y")
        except ValueError:
            continue

    return None


def obter_nome_instituicao():
    while True:
        print(atc('\n Qual o nome da câmara ou prefeitura?', "BLACK"))
        print(atc(' Utilize "CM" para Câmara ou "PF" para Prefeitura.', "BLACK"))
        print(atc(' Exemplo: CM Terra Rica\n', "BLACK"))

        nome = input("> ").strip()
        nome_padronizado = identificar_instituicao(nome)

        if nome_padronizado and validar_nome_pasta(nome_padronizado):
            print(atc(f"\n Instituição identificada: {nome_padronizado}", "GREEN"))
            return nome_padronizado

        print(atc('\n Nome inválido! Informe "CM" ou "PF" seguido do município.', "RED"))
        Pause()
        cls()


def obter_prazo():
    while True:
        prazo = input(atc("\n Defina o prazo de entrega do TR (DD/MM/AAAA): ", "YELLOW"))
        prazo_validado = validar_prazo(prazo)

        if prazo_validado:
            return prazo_validado

        print(atc("\n Data inválida! Utilize o formato DD/MM/AAAA.", "RED"))


def criar_pasta_padronizada():
    cls()
    print(atc(
        "\n========================== Defina os dados para criar a pasta ========================\n",
        "CYAN"
    ))

    nome = obter_nome_instituicao()
    prazo = obter_prazo()

    nova_pasta = CAMINHO_TERMOS / nome
    arquivo_prazo = nova_pasta / f"{prazo}.txt"

    print(atc("\n Criando pasta...", "YELLOW"))

    try:
        CAMINHO_TERMOS.mkdir(parents=True, exist_ok=True)

        pasta_existente = nova_pasta.exists()
        nova_pasta.mkdir(exist_ok=True)

        if arquivo_prazo.exists():
            print(atc("\n Já existe um arquivo para esse prazo!", "YELLOW"))
            print(atc(f"\n Arquivo: {arquivo_prazo}", "BLACK"))
            Pause()
            return

        with arquivo_prazo.open("x", encoding="utf-8"):
            pass

        if pasta_existente:
            print(atc("\n A pasta da instituição já existia!", "YELLOW"))
        else:
            print(atc("\n Pasta da instituição criada com sucesso!", "GREEN"))

        print(atc(f"\n Instituição...... {nome}", "CYAN"))
        print(atc(f" Prazo definido..... {prazo}", "CYAN"))
        print(atc('\n Pasta criada em "Termos Descritivos\\EM ANDAMENTO"!', "BLUE"))
        esperar(2)
        abrir_pasta(nova_pasta)

        Pause()

    except PermissionError:
        print(atc("\n Sem permissão para criar a pasta ou o arquivo!", "RED"))
        Pause()

    except OSError as erro:
        print(atc(f"\n Erro ao criar a estrutura de pastas: {erro}", "RED"))
        Pause()


Banner = r"""
=====================================================================================
   ______   ______    __    __   __    ______    __           ______   ______
  /\  == \ /\  __ \  /\ \  /\ "-.\ \  /\  ___\  /\ \         /\__  _\ /\  == \
  \ \  _-/ \ \  __ \ \ \ \ \ \ \-.  \ \ \  __\  \ \ \____    \/_/\ \/ \ \  __<
   \ \_\    \ \_\ \_\ \ \_\ \ \_\ "\_\ \ \ \__\  \ \ \___\       \  \  \ \_\ \_\
    \/_/     \/_/\/_/  \/_/  \/_/ \/_/  \/_____/  \/_____/        \/_/  \/_/ /_/

======================================================================================
"""


def Print_painel():
    print(Banner)
    print()
    print(Fore.LIGHTRED_EX + ' - Para abrir o conversor de PDF                  DIGITE...              [C]')
    print(Fore.LIGHTCYAN_EX + ' - Para abrir a pasta dos termos                  DIGITE...              [T]')
    print(Fore.YELLOW + ' - Para criar pasta padronizada                   DIGITE...              [P]')
    print()
    print(Fore.LIGHTGREEN_EX + ' - Para iniciar o "CompararDocs"                  DIGITE...              [1]')
    print(Fore.LIGHTGREEN_EX + ' - Para iniciar o "ProcurarDocs"                  DIGITE...              [2]')
    print(Fore.LIGHTBLUE_EX + ' - Para iniciar ambos os programas                DIGITE...              [3]')
    print(Fore.LIGHTBLACK_EX + ' - Para fechar o painel                           DIGITE...              [0]')


for caractere in Banner:
    print(Fore.LIGHTCYAN_EX + caractere, end="", flush=True)
    esperar(0.00012)

esperar(0.4)


while True:
    cls()
    Print_painel()

    resposta = input("\n> ").strip().lower()

    match resposta:
        case "0":
            print(atc("\n Encerrando...","RED","sim"))
            esperar(1)
            break
        case "c":
            print(atc(
                "\n Iniciando Chrome no link do site para conversão!",
                "YELLOW",
                "nao"
            ).center(87))

            esperar(1.3)

            subprocess.Popen([
                "cmd", "/c", "start", "chrome", LINK_CONVERSOR
            ])

        case "t":
            copiar_area_transferencia(str(CAMINHO_TERMOS))

            print(atc(
                "\n Caminho da pasta copiado para área de transferência!",
                "YELLOW",
                "nao"
            ).center(87))

            esperar(1.5)
            abrir_pasta(CAMINHO_TERMOS)
            Pause()

        case "p":
            criar_pasta_padronizada()

        case "1":
            RodarPrograma(*PROGRAMAS["1"])

        case "2":
            RodarPrograma(*PROGRAMAS["2"])

        case "3":
            RodarPrograma(*PROGRAMAS["2"])
            RodarPrograma(*PROGRAMAS["1"])

        case _:
            print(atc("\n Opção inválida!", "RED"))
            esperar(1)