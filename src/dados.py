# dados.py
# Responsável por estado inicial da partida, configuração de dificuldades
# e persistência do recorde.

# Pontuação e flags iniciais de uma partida
PONTOS_INICIAIS = 0
INDICE_FICHA_INICIAL = 0
HOUVE_INVASAO_INICIAL = False
HOUVE_ERRO_INICIAL = False

# Configuração dos níveis de dificuldade:
# - tempo_limite: segundos disponíveis para decidir cada ficha
# - quantidade_fichas: quantas fichas serão sorteadas na rodada
CONFIG_DIFICULDADE = {
    "facil": {
        "tempo_limite": 15,      # mais tempo por ficha
        "quantidade_fichas": 5,  # menos fichas
    },
    "medio": {
        "tempo_limite": 10,
        "quantidade_fichas": 8,
    },
    "dificil": {
        "tempo_limite": 6,       # pouco tempo
        "quantidade_fichas": 12, # mais fichas (usa o máximo disponível)
    },
}


def criar_estado_inicial(dificuldade="medio"):
    """
    Cria o dicionário de estado de uma nova partida.
    Inclui a dificuldade escolhida e o tempo restante da ficha atual.
    """
    config = CONFIG_DIFICULDADE.get(dificuldade, CONFIG_DIFICULDADE["medio"])
    return {
        "pontos": PONTOS_INICIAIS,
        "indice_ficha": INDICE_FICHA_INICIAL,
        "houve_invasao": HOUVE_INVASAO_INICIAL,
        "houve_erro": HOUVE_ERRO_INICIAL,
        "dificuldade": dificuldade,
        "tempo_restante": float(config["tempo_limite"]),
        "tempo_limite": config["tempo_limite"],
    }


def salvar_recorde(caminho_arquivo, pontuacao):
    """Grava a pontuação recorde em arquivo de texto simples."""
    with open(caminho_arquivo, "w", encoding="utf-8") as arquivo:
        arquivo.write(str(pontuacao))


def carregar_recorde(caminho_arquivo):
    """
    Lê o recorde salvo. Retorna 0 se o arquivo não existir
    ou estiver vazio/inválido.
    """
    try:
        with open(caminho_arquivo, "r", encoding="utf-8") as arquivo:
            conteudo = arquivo.read().strip()
            if conteudo == "":
                return 0
            return int(conteudo)
    except (FileNotFoundError, ValueError):
        return 0
