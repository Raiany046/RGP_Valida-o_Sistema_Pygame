# funcoes.py
# Regras de pontuação, validação de escolha, preparação de rodada
# e verificação de tempo esgotado.

import random
from .dados import CONFIG_DIFICULDADE

# Pontos ganhos por acerto correto
PONTOS_POR_ACERTO = 10

# Mapeia o tipo real da ficha para a escolha correta do jogador
ESCOLHA_CORRETA = {
    "valido": "valido",
    "invalido": "invalido",
    "hacker": "bloqueado",
}

# Combinações que caracterizam invasão (ex.: liberar um hacker)
ESCOLHAS_DE_INVASAO = {
    ("hacker", "valido"),
}

# Mensagens exibidas na tela final
MENSAGENS_FINAIS = {
    "invasao": "VOCÊ DEIXOU O SISTEMA SER INVADIDO",
    "erro": "Você protegeu o sistema, porém não validou da forma correta",
    "perfeito": "Você protegeu o sistema e validou da maneira correta",
}


def preparar_rodada(todas_fichas, dificuldade):
    """
    Prepara a lista de fichas da rodada conforme a dificuldade:
    - Opcionalmente filtra por campo 'dificuldade' (se existir na ficha)
    - Embaralha a lista
    - Corta na quantidade definida para o nível
    Se o filtro resultar em poucas fichas, usa a lista completa.
    """
    config = CONFIG_DIFICULDADE[dificuldade]
    quantidade = config["quantidade_fichas"]

    # Se as fichas tiverem a chave "dificuldade", filtra; senão, usa a lista geral
    fichas_filtradas = [
        f for f in todas_fichas
        if f.get("dificuldade", dificuldade).lower() == dificuldade.lower()
    ]

    # Garante que não falte ficha caso o filtro tenha poucos itens
    if len(fichas_filtradas) < quantidade:
        fichas_filtradas = list(todas_fichas)

    random.shuffle(fichas_filtradas)
    # Não pede mais fichas do que existem
    quantidade_final = min(quantidade, len(fichas_filtradas))
    return fichas_filtradas[:quantidade_final]


def verificar_tempo_esgotado(tempo_restante, ficha, pontos_atuais, houve_invasao, houve_erro):
    """
    Define a penalidade caso o cronômetro zere antes do clique do jogador.
    - Se a ficha atual for de um hacker e o tempo acabar: conta como invasão
      (pontos zerados).
    - Caso contrário: marca como erro (não zera pontos, mas impede 'perfeito').
    Retorna (tempo_esgotado: bool, pontos, houve_invasao, houve_erro).
    """
    if tempo_restante <= 0:
        tipo_real = ficha["tipo"].lower()
        # Deixar o tempo acabar na vez de um hacker é tratado como falha grave
        if tipo_real == "hacker":
            pontos_atuais = 0
            houve_invasao = True
        else:
            houve_erro = True
        return True, pontos_atuais, houve_invasao, houve_erro

    return False, pontos_atuais, houve_invasao, houve_erro


def avaliar_escolha(ficha, escolha_jogador, pontos_atuais, houve_invasao, houve_erro):
    """
    Avalia a decisão do jogador sobre a ficha atual.
    - Aceitar um hacker (valido + hacker) = invasão e zera pontos.
    - Escolha correta = +10 pontos.
    - Qualquer outra escolha errada = marca erro (partida continua).
    """
    tipo_real = ficha["tipo"].lower()

    if (tipo_real, escolha_jogador) in ESCOLHAS_DE_INVASAO:
        pontos_atuais = 0
        houve_invasao = True
    elif escolha_jogador == ESCOLHA_CORRETA.get(tipo_real):
        pontos_atuais += PONTOS_POR_ACERTO
    else:
        houve_erro = True

    return pontos_atuais, houve_invasao, houve_erro


def obter_mensagem_final(houve_invasao, houve_erro):
    """Retorna a mensagem de fim de partida conforme o desempenho."""
    if houve_invasao:
        return MENSAGENS_FINAIS["invasao"]
    if houve_erro:
        return MENSAGENS_FINAIS["erro"]
    return MENSAGENS_FINAIS["perfeito"]


def calcular_pontos(pontos_atual, pontos_ganhos):
    """Soma pontos (função auxiliar usada também nos testes)."""
    return pontos_atual + pontos_ganhos


def tomar_dano(vida_atual, dano):
    """Reduz vidas (mantida para compatibilidade com testes/template)."""
    return vida_atual - dano


def jogador_perdeu(vidas):
    """Indica se o jogador perdeu por falta de vidas."""
    return vidas <= 0


def limitar_valor(valor, minimo, maximo):
    """Garante que o valor fique dentro do intervalo [minimo, maximo]."""
    if valor < minimo:
        return minimo
    if valor > maximo:
        return maximo
    return valor


def verificar_colisao(retangulo_1, retangulo_2):
    """Verifica colisão entre dois retângulos pygame."""
    return retangulo_1.colliderect(retangulo_2)
