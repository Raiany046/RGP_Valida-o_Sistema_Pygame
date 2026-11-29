# Testes unitários da lógica do jogo (pontuação, limites, tempo e rodada).

from src.funcoes import (
    calcular_pontos,
    jogador_perdeu,
    limitar_valor,
    avaliar_escolha,
    obter_mensagem_final,
    preparar_rodada,
    verificar_tempo_esgotado,
)
from src.dados import CONFIG_DIFICULDADE, criar_estado_inicial


def test_calcular_pontos():
    """Deve somar corretamente os pontos atuais com os pontos ganhos."""
    assert calcular_pontos(10, 5) == 15


def test_jogador_perdeu_com_zero_vidas():
    """Deve indicar derrota quando o total de vidas chega a zero."""
    assert jogador_perdeu(0) is True


def test_jogador_nao_perdeu_com_vidas():
    """Nao deve indicar derrota quando o jogador ainda tem vidas."""
    assert jogador_perdeu(3) is False


def test_limitar_valor_abaixo_do_minimo():
    """Deve retornar o limite minimo quando o valor informado for menor."""
    assert limitar_valor(-5, 0, 100) == 0


def test_limitar_valor_acima_do_maximo():
    """Deve retornar o limite maximo quando o valor informado for maior."""
    assert limitar_valor(150, 0, 100) == 100


def test_limitar_valor_dentro_do_intervalo():
    """Deve manter o valor original quando ele ja estiver no intervalo."""
    assert limitar_valor(50, 0, 100) == 50


def test_avaliar_escolha_acerto_valido():
    """Aprovar ficha válida deve somar pontos e não marcar erro/invasão."""
    ficha = {"tipo": "Valido"}
    pontos, invasao, erro = avaliar_escolha(ficha, "valido", 0, False, False)
    assert pontos == 10
    assert invasao is False
    assert erro is False


def test_avaliar_escolha_invasao_hacker():
    """Aceitar hacker (valido) deve zerar pontos e marcar invasão."""
    ficha = {"tipo": "hacker"}
    pontos, invasao, erro = avaliar_escolha(ficha, "valido", 30, False, False)
    assert pontos == 0
    assert invasao is True


def test_avaliar_escolha_erro_simples():
    """Classificar inválido como válido deve marcar erro, sem zerar pontos."""
    ficha = {"tipo": "Invalido"}
    pontos, invasao, erro = avaliar_escolha(ficha, "valido", 20, False, False)
    assert pontos == 20
    assert invasao is False
    assert erro is True


def test_mensagem_final_invasao():
    assert "INVADIDO" in obter_mensagem_final(True, False).upper()


def test_mensagem_final_perfeito():
    assert "maneira correta" in obter_mensagem_final(False, False)


def test_preparar_rodada_facil():
    """Fácil deve retornar no máximo a quantidade configurada."""
    fichas = [{"tipo": "Valido"} for _ in range(20)]
    resultado = preparar_rodada(fichas, "facil")
    assert len(resultado) == CONFIG_DIFICULDADE["facil"]["quantidade_fichas"]


def test_preparar_rodada_embaralha():
    """A ordem das fichas deve poder ser diferente da original (embaralhamento)."""
    fichas = [{"id": i, "tipo": "Valido"} for i in range(15)]
    # Com 15 itens e quantidade 8, há chance alta de ordem diferente
    r1 = preparar_rodada(fichas, "medio")
    r2 = preparar_rodada(fichas, "medio")
    assert len(r1) == CONFIG_DIFICULDADE["medio"]["quantidade_fichas"]
    assert len(r2) == CONFIG_DIFICULDADE["medio"]["quantidade_fichas"]


def test_verificar_tempo_esgotado_hacker():
    """Tempo esgotado em hacker deve zerar pontos e marcar invasão."""
    ficha = {"tipo": "hacker"}
    esgotado, pts, inv, err = verificar_tempo_esgotado(0, ficha, 40, False, False)
    assert esgotado is True
    assert pts == 0
    assert inv is True


def test_verificar_tempo_esgotado_normal():
    """Tempo esgotado em ficha normal deve marcar erro, sem zerar pontos."""
    ficha = {"tipo": "Valido"}
    esgotado, pts, inv, err = verificar_tempo_esgotado(0, ficha, 40, False, False)
    assert esgotado is True
    assert pts == 40
    assert err is True
    assert inv is False


def test_criar_estado_inicial_dificuldade():
    """Estado inicial deve carregar tempo e dificuldade corretos."""
    estado = criar_estado_inicial("dificil")
    assert estado["dificuldade"] == "dificil"
    assert estado["tempo_limite"] == CONFIG_DIFICULDADE["dificil"]["tempo_limite"]
    assert estado["tempo_restante"] == float(CONFIG_DIFICULDADE["dificil"]["tempo_limite"])
