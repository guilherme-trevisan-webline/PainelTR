import subprocess
import time
import os
from colorama import Fore, init

# Tamanho do CMD = "cols=87 lines=25"

init(autoreset=True)

def RodarPrograma(programa, porta):
    subprocess.Popen(
        [
            "python",
            "-m",
            "streamlit",
            "run",
            f"Logica\{programa}",
            "--server.headless",
            "true"
        ]
    )
    texto = '-'*29 + f" Iniciando {programa} ! " + '-'*29
    print()
    print(Fore.LIGHTBLUE_EX + texto)
    print()
    time.sleep(1.6)
    os.system(f'start chrome "http://localhost:{porta}"')

def alterar_cor(texto, cor, claro): # Mesma função de alterar cor do "OpenWebcamara"
    if texto: 
        match claro.strip().lower():
            case "sim":
                nomecor = f"LIGHT{cor.upper()}_EX"
                coloracao = getattr(Fore, nomecor)
            case "nao":
                nomecor = f"{cor.upper()}"
                coloracao = getattr(Fore, nomecor)
        resultado = (coloracao + f'{texto}')
        return resultado
    else: print('Você chamou a função "alterar_cor" sem usar texto!')

atc = alterar_cor # Abrevio o nome pra n ficar enorme na hora de escrever o codigo

def Pause():
    input(Fore.LIGHTBLACK_EX + "\n Pressione ENTER para continuar...\n")

def cls():
    os.system('cls')

def esperar(tempo):
    time.sleep(float(tempo))


Banner = """\n=====================================================================================
   ______   ______    __    __   __    ______    __           ______   ______    
  /\  == \ /\  __ \  /\ \  /\ "-.\ \  /\  ___\  /\ \         /\__  _\ /\  == \   
  \ \  _-/ \ \  __ \ \ \ \ \ \ \-.  \ \ \  __\  \ \ \____    \/_/\ \/ \ \  __<   
   \ \_\    \ \_\ \_\ \ \_\ \ \_\ "\_\ \ \ \__\  \ \ \___\       \  \  \ \_\ \_\ 
    \/_/     \/_/\/_/  \/_/  \/_/ \/_/  \/_____/  \/_____/        \/_/  \/_/ /_/ 
                                                                                    
======================================================================================
""" 

def Print_painel(): # Transormei em função para poder usar no while 
    print(Banner)
    print()
    print(Fore.LIGHTRED_EX + ' - Para abrir o conversor de PDF                  DIGITE...              [C]')
    print(Fore.LIGHTCYAN_EX + ' - Para abrir a pasta dos termos                  DIGITE...              [T]')
    print(Fore.YELLOW +       ' - Para criar pasta padronizada                   DIGITE...              [P]')
    print()
    print(Fore.LIGHTGREEN_EX + ' - Para iniciar o "CompararDocs"                  DIGITE...              [1]')
    print(Fore.LIGHTGREEN_EX + ' - Para iniciar o "ProcurarDocs"                  DIGITE...              [2]')
    print(Fore.LIGHTBLUE_EX  + ' - Para iniciar ambos os programas                DIGITE...              [3]')


# ========================= ANIMAÇÃO DO BANNER ========================= #
for caractere in Banner:
    print(Fore.LIGHTCYAN_EX + caractere, end="", flush=True)
    esperar(0.00012)
    
esperar(0.4) # Delay que fica após terminar de "desenhar o banner"
# ====================================================================== #


while True:
    cls()
    Print_painel()
    resposta = input("\n> ")
    resposta = str(resposta).replace(' ', '').lower()
    match resposta:
        case "c":
            caminho = "https://www.ilovepdf.com/pt/pdf_para_word"
            texto = atc("Iniciando Chrome no link do site para conversão!", "yellow", "nao").center(87, " ")
            print()
            print(texto)
            esperar(1.3)
            os.system(f'start chrome "{caminho}"')
        case "t":
            caminho = "C:\Webline_arquivos\ANÁLISE DE TERMOS DESCRITIVOS\Termos Descritivos\EM ANDAMENTO"
            os.system(f'echo {caminho} | clip') # Aqui eu mando o cmd copiar o caminho da pasta
            texto = atc("Caminho da pasta copiado para área de transferência!, abrindo pasta...", "yellow", "nao").center(87, " ")
            print()
            print(texto)
            esperar(1.5)
            os.system(f'start explorer "{caminho}"')
        case "p":
            while True:
                cls()
                print(atc('\n========================== Defina os dados para criar a pasta ========================\n', "CYAN", "SIM"))
                print(atc(' Qual o nome da câmara? (use "CM", ou no caso de prefeitura digite "PF")', "BLACK", "SIM"))
                print(atc(' Exemplo: "CM Terra rica" --> "CÂMARA MUNICIPAL DE TERRA RICA"\n', "BLACK", "SIM"))
                nome = input('\n> ')
                nome = str(nome).upper().replace(" ", "")

                if "CM" in nome:
                    print(atc("\n Câmara identificada!", "GREEN", "SIM"))
                    nome = nome.replace("CM", "CÂMARA MUNICIPAL DE ")
                    break
                elif "PF" in nome:
                    print(atc("\n Prefeitura identificada!", "GREEN", "SIM"))
                    nome = nome.replace("PF", "PREFEITURA MUNICIPAL DE ")
                    break
                else: 
                    print('\n O nome deve conter "CM" ou "PF" no inicio.')
                    Pause()
                    cls()
                    Print_painel()
            prazo = input(atc('\n Defina o prazo de entrega do TR: ', "YELLOW", "SIM"))
            prazo = str(prazo).replace(" ", "").replace("/", "-").replace(".", "-")
            print(" Criando pasta...")
            caminho = r"C:\Webline_arquivos\ANÁLISE DE TERMOS DESCRITIVOS\Termos Descritivos\EM ANDAMENTO"
            nova_pasta = os.path.join(caminho, nome)
            os.makedirs(nova_pasta, exist_ok=True)
            txt = os.path.join(nova_pasta, f"{prazo}.txt")
            with open(txt, "w") as f:
                pass # Cria o arquivo vazio
            esperar(2)
            print(atc(' Pasta criada em "Termos Descritivos\EM ANDAMENTO"!', "BLUE", "SIM"))
            Pause()
        case "1":
            RodarPrograma("CompararDocs.py", "8502")
        case "2":
            RodarPrograma("ProcurarDocs.py", "8501")
        case "3":
            RodarPrograma("ProcurarDocs.py", "8501")
            RodarPrograma("CompararDocs.py", "8502")
        case _:
            pass