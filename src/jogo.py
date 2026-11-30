# jogo.py
# Loop principal do jogo Firewall.IA
# Telas: INICIO -> DIFICULDADE -> REGRAS -> JOGO -> FINAL

import os
import sys
import pygame

from fichas import FICHAS
from funcoes import (
    avaliar_escolha,
    obter_mensagem_final,
    preparar_rodada,
    verificar_tempo_esgotado,
)
from dados import criar_estado_inicial, salvar_recorde, carregar_recorde


# Paleta clean: fundo escuro, superficies claras o bastante para ler, acentos pontuais
BG = (10, 14, 24)
SURFACE = (18, 24, 38)
SURFACE_2 = (24, 32, 50)
BORDA = (48, 60, 88)
TEXTO = (244, 247, 252)
SUAVE = (148, 162, 190)
AZUL = (88, 140, 255)
VERDE = (52, 199, 142)
AMARELO = (232, 176, 64)
VERMELHO = (232, 84, 104)
BRANCO = (255, 255, 255)

FONT_REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def _fonte(tamanho, bold=False):
    caminho = FONT_BOLD if bold else FONT_REG
    if os.path.exists(caminho):
        return pygame.font.Font(caminho, tamanho)
    return pygame.font.SysFont("arial", tamanho, bold=bold)


def _painel(superficie, rect, cor=SURFACE, raio=16, borda=BORDA):
    sombra = pygame.Surface((rect.w + 12, rect.h + 12), pygame.SRCALPHA)
    pygame.draw.rect(sombra, (0, 0, 0, 70), sombra.get_rect(), border_radius=raio)
    superficie.blit(sombra, (rect.x - 2, rect.y + 4))
    pygame.draw.rect(superficie, cor, rect, border_radius=raio)
    pygame.draw.rect(superficie, borda, rect, 1, border_radius=raio)


def _botao(superficie, rect, texto, fonte, preenchido, cor, hover=False):
    """Botao preenchido (acao principal) ou contorno (secundario)."""
    if preenchido:
        fundo = tuple(min(255, c + (18 if hover else 0)) for c in cor)
        pygame.draw.rect(superficie, fundo, rect, border_radius=12)
        cor_texto = (12, 16, 28) if cor == BRANCO else BRANCO
    else:
        fundo = (255, 255, 255, 18) if hover else (255, 255, 255, 8)
        layer = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(layer, fundo, layer.get_rect(), border_radius=12)
        pygame.draw.rect(layer, (*cor, 180), layer.get_rect(), 1, border_radius=12)
        superficie.blit(layer, rect.topleft)
        cor_texto = TEXTO
        if texto:
            render = fonte.render(texto, True, cor_texto)
            superficie.blit(render, render.get_rect(center=rect.center))
        return
    if texto:
        render = fonte.render(texto, True, cor_texto)
        superficie.blit(render, render.get_rect(center=rect.center))


def _quebrar(texto, fonte, largura_max):
    palavras = str(texto).split(" ")
    linhas, atual = [], ""
    for palavra in palavras:
        teste = f"{atual} {palavra}".strip()
        if fonte.size(teste)[0] <= largura_max:
            atual = teste
        else:
            if atual:
                linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas or [""]


def _texto(superficie, texto, fonte, cor, x, y, largura, espaco=22):
    linhas = _quebrar(texto, fonte, largura)
    for i, linha in enumerate(linhas):
        superficie.blit(fonte.render(linha, True, cor), (x, y + i * espaco))
    return len(linhas) * espaco


def _arredondar(imagem, raio):
    """Recorta a foto com cantos arredondados."""
    w, h = imagem.get_size()
    saida = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(saida, (255, 255, 255, 255), (0, 0, w, h), border_radius=raio)
    saida.blit(imagem, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    # A imagem original pode nao ter alpha util; aplica mascara de verdade
    mascara = pygame.Surface((w, h), pygame.SRCALPHA)
    pygame.draw.rect(mascara, (255, 255, 255, 255), (0, 0, w, h), border_radius=raio)
    base = imagem.convert_alpha()
    base.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return base


def executar_jogo():
    """Ponto de entrada do loop principal do jogo."""
    pygame.init()

    largura, altura = 800, 600
    tela = pygame.display.set_mode((largura, altura))
    pygame.display.set_caption("Firewall.IA")

    fundo = pygame.Surface((largura, altura))
    for y in range(altura):
        t = y / altura
        pygame.draw.line(
            fundo,
            (int(11 + 8 * t), int(15 + 10 * t), int(26 + 14 * t)),
            (0, y),
            (largura, y),
        )
    brilho = pygame.Surface((largura, altura), pygame.SRCALPHA)
    pygame.draw.circle(brilho, (90, 130, 210, 34), (largura // 2, 160), 260)
    fundo.blit(brilho, (0, 0))

    relogio = pygame.time.Clock()
    rodando = True
    tela_atual = "INICIO"

    estado = criar_estado_inicial()
    fichas_rodada = list(FICHAS)
    arquivo_recorde = "data/recorde.txt"
    recorde = carregar_recorde(arquivo_recorde)

    btn_jogar = pygame.Rect(250, 408, 300, 50)
    btn_iniciar = pygame.Rect(250, 536, 300, 46)
    btn_reiniciar = pygame.Rect(250, 430, 300, 50)
    btn_facil = pygame.Rect(180, 188, 440, 78)
    btn_medio = pygame.Rect(180, 282, 440, 78)
    btn_dificil = pygame.Rect(180, 376, 440, 78)
    btn_voltar = pygame.Rect(28, 536, 120, 40)
    btn_valido = pygame.Rect(28, 524, 236, 52)
    btn_invalido = pygame.Rect(282, 524, 236, 52)
    btn_bloqueado = pygame.Rect(536, 524, 236, 52)

    f_logo = _fonte(40, True)
    f_titulo = _fonte(26, True)
    f_sub = _fonte(16, True)
    f_texto = _fonte(16)
    f_pequena = _fonte(13)
    f_botao = _fonte(15, True)
    f_numero = _fonte(22, True)
    f_label = _fonte(11, True)

    def carregar_foto(ficha, tamanho=(128, 128)):
        caminho = ficha.get("imagem", "")
        if not caminho:
            return None
        try:
            img = pygame.image.load(caminho).convert_alpha()
            return _arredondar(pygame.transform.smoothscale(img, tamanho), 16)
        except (FileNotFoundError, pygame.error):
            return None

    def iniciar_partida(dificuldade):
        nonlocal estado, fichas_rodada, foto_atual, tela_atual
        estado = criar_estado_inicial(dificuldade)
        fichas_rodada = preparar_rodada(FICHAS, dificuldade)
        foto_atual = carregar_foto(fichas_rodada[0]) if fichas_rodada else None
        tela_atual = "REGRAS"

    foto_atual = carregar_foto(FICHAS[0]) if FICHAS else None
    mouse = (0, 0)

    def fundo_tela():
        tela.blit(fundo, (0, 0))

    def barra_tempo(x, y, w, h, restante, limite):
        pygame.draw.rect(tela, (12, 16, 28), (x, y, w, h), border_radius=6)
        proporcao = max(0.0, min(1.0, restante / limite)) if limite else 0
        cor = VERDE if proporcao > 0.5 else AMARELO if proporcao > 0.25 else VERMELHO
        preenchido = int(w * proporcao)
        if preenchido > 0:
            pygame.draw.rect(tela, cor, (x, y, preenchido, h), border_radius=6)

    def cartao_nivel(rect, nome, detalhe, cor):
        hover = rect.collidepoint(mouse)
        _painel(tela, rect, SURFACE_2 if hover else SURFACE, raio=14)
        pygame.draw.rect(tela, cor, (rect.x, rect.y + 14, 4, rect.h - 28), border_radius=2)
        tela.blit(f_sub.render(nome, True, TEXTO), (rect.x + 24, rect.y + 16))
        tela.blit(f_texto.render(detalhe, True, SUAVE), (rect.x + 24, rect.y + 42))

    while rodando:
        dt = relogio.tick(60) / 1000.0
        mouse = pygame.mouse.get_pos()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False

            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                pos = evento.pos

                if tela_atual == "INICIO" and btn_jogar.collidepoint(pos):
                    tela_atual = "DIFICULDADE"

                elif tela_atual == "DIFICULDADE":
                    if btn_facil.collidepoint(pos):
                        iniciar_partida("facil")
                    elif btn_medio.collidepoint(pos):
                        iniciar_partida("medio")
                    elif btn_dificil.collidepoint(pos):
                        iniciar_partida("dificil")
                    elif btn_voltar.collidepoint(pos):
                        tela_atual = "INICIO"

                elif tela_atual == "REGRAS" and btn_iniciar.collidepoint(pos):
                    estado["tempo_restante"] = float(estado["tempo_limite"])
                    tela_atual = "JOGO"

                elif tela_atual == "JOGO":
                    escolha = None
                    if btn_valido.collidepoint(pos):
                        escolha = "valido"
                    elif btn_invalido.collidepoint(pos):
                        escolha = "invalido"
                    elif btn_bloqueado.collidepoint(pos):
                        escolha = "bloqueado"

                    if escolha is not None and estado["indice_ficha"] < len(fichas_rodada):
                        ficha_atual = fichas_rodada[estado["indice_ficha"]]
                        (
                            estado["pontos"],
                            estado["houve_invasao"],
                            estado["houve_erro"],
                        ) = avaliar_escolha(
                            ficha_atual,
                            escolha,
                            estado["pontos"],
                            estado["houve_invasao"],
                            estado["houve_erro"],
                        )
                        estado["indice_ficha"] += 1
                        if estado["indice_ficha"] < len(fichas_rodada):
                            foto_atual = carregar_foto(fichas_rodada[estado["indice_ficha"]])
                            estado["tempo_restante"] = float(estado["tempo_limite"])
                        else:
                            if estado["pontos"] > recorde:
                                recorde = estado["pontos"]
                                salvar_recorde(arquivo_recorde, recorde)
                            tela_atual = "FINAL"

                elif tela_atual == "FINAL" and btn_reiniciar.collidepoint(pos):
                    estado = criar_estado_inicial()
                    fichas_rodada = list(FICHAS)
                    foto_atual = carregar_foto(FICHAS[0]) if FICHAS else None
                    tela_atual = "INICIO"

        if tela_atual == "JOGO" and estado["indice_ficha"] < len(fichas_rodada):
            estado["tempo_restante"] -= dt
            ficha_atual = fichas_rodada[estado["indice_ficha"]]
            esgotado, pts, inv, err = verificar_tempo_esgotado(
                estado["tempo_restante"],
                ficha_atual,
                estado["pontos"],
                estado["houve_invasao"],
                estado["houve_erro"],
            )
            if esgotado:
                estado["pontos"] = pts
                estado["houve_invasao"] = inv
                estado["houve_erro"] = err
                estado["indice_ficha"] += 1
                if estado["indice_ficha"] < len(fichas_rodada):
                    foto_atual = carregar_foto(fichas_rodada[estado["indice_ficha"]])
                    estado["tempo_restante"] = float(estado["tempo_limite"])
                else:
                    if estado["pontos"] > recorde:
                        recorde = estado["pontos"]
                        salvar_recorde(arquivo_recorde, recorde)
                    tela_atual = "FINAL"

        # ---------- desenho ----------
        if tela_atual == "INICIO":
            fundo_tela()
            card = pygame.Rect(160, 78, 480, 400)
            _painel(tela, card, raio=20)
            pygame.draw.rect(tela, AZUL, (card.x + 48, card.y + 48, 36, 4), border_radius=2)
            marca = f_pequena.render("SISTEMA DE TRIAGEM", True, AZUL)
            tela.blit(marca, (card.x + 48, card.y + 68))
            tela.blit(f_logo.render("Firewall.IA", True, TEXTO), (card.x + 48, card.y + 100))
            _texto(
                tela,
                "Valide cadastros em tempo real. Aprove quem é legítimo, recuse dados inconsistentes e bloqueie tentativas de invasão.",
                f_texto,
                SUAVE,
                card.x + 48,
                card.y + 168,
                384,
                24,
            )
            tela.blit(
                f_pequena.render(f"Recorde  {recorde} pts", True, SUAVE),
                (card.x + 48, card.y + 268),
            )
            _botao(tela, btn_jogar, "Começar", f_botao, True, AZUL, btn_jogar.collidepoint(mouse))

        elif tela_atual == "DIFICULDADE":
            fundo_tela()
            tela.blit(f_titulo.render("Dificuldade", True, TEXTO), (180, 78))
            tela.blit(
                f_texto.render("O tempo e a quantidade de fichas mudam com o nível.", True, SUAVE),
                (180, 118),
            )
            cartao_nivel(btn_facil, "Fácil", "15 segundos  ·  5 fichas", VERDE)
            cartao_nivel(btn_medio, "Médio", "10 segundos  ·  8 fichas", AMARELO)
            cartao_nivel(btn_dificil, "Difícil", "6 segundos  ·  até 12 fichas", VERMELHO)
            _botao(tela, btn_voltar, "Voltar", f_botao, False, SUAVE, btn_voltar.collidepoint(mouse))

        elif tela_atual == "REGRAS":
            fundo_tela()
            tela.blit(f_titulo.render("Como decidir", True, TEXTO), (28, 22))
            nivel = estado["dificuldade"].capitalize()
            tela.blit(
                f_pequena.render(
                    f"{nivel}   ·   {estado['tempo_limite']}s por ficha",
                    True,
                    SUAVE,
                ),
                (28, 56),
            )

            explicacoes = [
                (VERDE, "Válido", "Libere o cadastro.", "Nome, idade e CEP coerentes, sem nada fora do lugar."),
                (AMARELO, "Inválido", "Recuse o erro.", "Número no nome, campos trocados, país no CEP ou dado sem sentido."),
                (VERMELHO, "Bloqueado", "Barre o hacker.", "Código, buffer overflow ou qualquer tentativa clara de invasão."),
            ]
            for i, (cor, titulo, frase, detalhe) in enumerate(explicacoes):
                rect = pygame.Rect(28 + i * 252, 92, 240, 268)
                _painel(tela, rect, raio=16)
                pygame.draw.circle(tela, cor, (rect.x + 28, rect.y + 34), 7)
                tela.blit(f_sub.render(titulo, True, TEXTO), (rect.x + 46, rect.y + 24))
                _texto(tela, frase, f_sub, cor, rect.x + 20, rect.y + 72, 200, 22)
                _texto(tela, detalhe, f_texto, SUAVE, rect.x + 20, rect.y + 118, 200, 22)

            aviso = pygame.Rect(28, 372, 744, 100)
            _painel(tela, aviso, raio=14)
            tela.blit(f_sub.render("Se errar a gravidade", True, TEXTO), (aviso.x + 20, aviso.y + 16))
            _texto(
                tela,
                "Aceitar um hacker, ou deixar o tempo acabar nele, zera a pontuação. Outros erros não zeram, mas impedem o resultado perfeito.",
                f_texto,
                SUAVE,
                aviso.x + 20,
                aviso.y + 44,
                700,
                20,
            )
            _botao(
                tela,
                btn_iniciar,
                "Começar partida",
                f_botao,
                True,
                AZUL,
                btn_iniciar.collidepoint(mouse),
            )

        elif tela_atual == "JOGO":
            fundo_tela()

            hud = pygame.Rect(28, 16, 744, 56)
            _painel(tela, hud, raio=14)
            tela.blit(f_label.render("PONTOS", True, SUAVE), (48, 24))
            tela.blit(f_numero.render(str(estado["pontos"]), True, TEXTO), (48, 38))
            tela.blit(f_label.render("PROGRESSO", True, SUAVE), (180, 24))
            tela.blit(
                f_sub.render(
                    f"{estado['indice_ficha'] + 1}  /  {len(fichas_rodada)}",
                    True,
                    TEXTO,
                ),
                (180, 40),
            )
            tela.blit(f_label.render("NÍVEL", True, SUAVE), (340, 24))
            tela.blit(f_sub.render(estado["dificuldade"].capitalize(), True, TEXTO), (340, 40))

            tempo_int = max(0, int(estado["tempo_restante"] + 0.999))
            cor_tempo = VERMELHO if estado["tempo_restante"] <= 3 else AMARELO if estado["tempo_restante"] <= 6 else TEXTO
            tela.blit(f_label.render("TEMPO", True, SUAVE), (560, 24))
            barra_tempo(620, 28, 120, 8, estado["tempo_restante"], estado["tempo_limite"])
            tela.blit(f_sub.render(f"{tempo_int}s", True, cor_tempo), (620, 40))

            if estado["indice_ficha"] < len(fichas_rodada):
                ficha = fichas_rodada[estado["indice_ficha"]]
                card = pygame.Rect(28, 86, 744, 414)
                _painel(tela, card, raio=18)
                tela.blit(f_label.render("FICHA DE CADASTRO", True, SUAVE), (52, 108))

                if foto_atual:
                    moldura = foto_atual.get_rect(topleft=(52, 148))
                    pygame.draw.rect(tela, BORDA, moldura.inflate(2, 2), 1, border_radius=16)
                    tela.blit(foto_atual, moldura)

                campos = [
                    ("NOME", ficha["nome"]),
                    ("IDADE", ficha["idade"]),
                    ("CEP", ficha["cep"]),
                ]
                y = 148
                for rotulo, valor in campos:
                    linha = pygame.Rect(210, y, 530, 72)
                    pygame.draw.rect(tela, (14, 18, 30), linha, border_radius=12)
                    tela.blit(f_label.render(rotulo, True, AZUL), (linha.x + 16, linha.y + 10))
                    _texto(tela, str(valor), f_sub, TEXTO, linha.x + 16, linha.y + 32, 490, 20)
                    y += 84

            for rect, rotulo, cor in (
                (btn_valido, "Válido", VERDE),
                (btn_invalido, "Inválido", AMARELO),
                (btn_bloqueado, "Bloqueado", VERMELHO),
            ):
                hover = rect.collidepoint(mouse)
                layer = pygame.Surface(rect.size, pygame.SRCALPHA)
                pygame.draw.rect(layer, (*cor, 36 if hover else 22), layer.get_rect(), border_radius=12)
                pygame.draw.rect(layer, cor, layer.get_rect(), 1, border_radius=12)
                tela.blit(layer, rect.topleft)
                ponto = pygame.Rect(rect.x + 18, rect.centery - 5, 10, 10)
                pygame.draw.rect(tela, cor, ponto, border_radius=5)
                tela.blit(f_botao.render(rotulo, True, TEXTO), (rect.x + 38, rect.centery - 9))

        elif tela_atual == "FINAL":
            fundo_tela()
            card = pygame.Rect(140, 90, 520, 420)
            _painel(tela, card, raio=20)

            if estado["houve_invasao"]:
                cor_msg, status = VERMELHO, "Invasão"
            elif estado["houve_erro"]:
                cor_msg, status = AMARELO, "Com ressalvas"
            else:
                cor_msg, status = VERDE, "Protegido"

            pygame.draw.circle(tela, cor_msg, (largura // 2, 168), 8)
            st = f_pequena.render(status.upper(), True, cor_msg)
            tela.blit(st, st.get_rect(center=(largura // 2, 196)))

            mensagem = obter_mensagem_final(estado["houve_invasao"], estado["houve_erro"])
            linhas = _quebrar(mensagem, f_sub, 420)
            y = 230
            for linha in linhas:
                render = f_sub.render(linha, True, TEXTO)
                tela.blit(render, render.get_rect(center=(largura // 2, y)))
                y += 26

            pontos = f_logo.render(str(estado["pontos"]), True, TEXTO)
            tela.blit(pontos, pontos.get_rect(center=(largura // 2, 340)))
            extra = f_pequena.render(
                f"pontos   ·   recorde {recorde}   ·   {estado['dificuldade']}",
                True,
                SUAVE,
            )
            tela.blit(extra, extra.get_rect(center=(largura // 2, 378)))
            _botao(
                tela,
                btn_reiniciar,
                "Jogar novamente",
                f_botao,
                True,
                AZUL,
                btn_reiniciar.collidepoint(mouse),
            )

        pygame.display.flip()

    pygame.quit()
    sys.exit()
if __name__ == "__main__":
    executar_jogo()