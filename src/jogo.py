# jogo.py
# Loop principal do jogo Firewall.IA
# Visual moderno: paineis, botoes estilizados e tela de regras clara.
# Telas: INICIO -> DIFICULDADE -> REGRAS -> JOGO -> FINAL

import sys
import pygame

from .fichas import FICHAS
from .funcoes import (
    avaliar_escolha,
    obter_mensagem_final,
    preparar_rodada,
    verificar_tempo_esgotado,
)
from .dados import criar_estado_inicial, salvar_recorde, carregar_recorde


# ---------- PALETA E HELPERS DE UI ----------
COR_FUNDO = (12, 16, 28)
COR_PAINEL = (22, 28, 44)
COR_PAINEL_BORDA = (55, 70, 100)
COR_TEXTO = (235, 240, 250)
COR_TEXTO_SUAVE = (160, 175, 200)
COR_DESTAQUE = (70, 140, 255)
COR_VÁLIDO = (46, 180, 110)
COR_INVÁLIDO = (220, 160, 40)
COR_BLOQUEADO = (210, 55, 70)
COR_FACIL = (50, 170, 110)
COR_MÉDIO = (210, 150, 40)
COR_DIFÍCIL = (190, 55, 70)


def _sombra(superficie, rect, raio=12, offset=4, alpha=60):
    """Desenha uma sombra suave atras de um retangulo."""
    sombra = pygame.Surface((rect.width + offset * 2, rect.height + offset * 2), pygame.SRCALPHA)
    pygame.draw.rect(sombra, (0, 0, 0, alpha), sombra.get_rect(), border_radius=raio)
    superficie.blit(sombra, (rect.x - offset // 2, rect.y + offset // 2))


def _painel(superficie, rect, cor=COR_PAINEL, borda=COR_PAINEL_BORDA, raio=14):
    """Painel arredondado com borda e sombra leve."""
    _sombra(superficie, rect, raio=raio)
    pygame.draw.rect(superficie, cor, rect, border_radius=raio)
    pygame.draw.rect(superficie, borda, rect, 2, border_radius=raio)


def _botao(superficie, rect, texto, fonte, cor_fundo, cor_texto=(255, 255, 255), raio=10, hover=False):
    """Botao moderno com destaque no hover."""
    cor = tuple(min(255, c + 25) for c in cor_fundo) if hover else cor_fundo
    _sombra(superficie, rect, raio=raio, offset=3, alpha=50)
    pygame.draw.rect(superficie, cor, rect, border_radius=raio)
    pygame.draw.rect(superficie, (255, 255, 255), rect, 1, border_radius=raio)
    if texto:
        render = fonte.render(texto, True, cor_texto)
        superficie.blit(render, render.get_rect(center=rect.center))


def _texto_multilinha(superficie, texto, fonte, cor, x, y, largura_max, espaco=22):
    """Quebra texto em linhas e desenha; retorna altura usada."""
    palavras = texto.split(" ")
    linhas = []
    atual = ""
    for p in palavras:
        teste = f"{atual} {p}".strip()
        if fonte.size(teste)[0] <= largura_max:
            atual = teste
        else:
            if atual:
                linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    for i, linha in enumerate(linhas):
        superficie.blit(fonte.render(linha, True, cor), (x, y + i * espaco))
    return len(linhas) * espaco


def executar_jogo():
    """Ponto de entrada do loop principal do jogo."""
    pygame.init()

    LARGURA, ALTURA = 800, 600
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Firewall.IA")

    # Fundos (usados com overlay escuro para manter a estetica moderna)
    fundo_inicio = pygame.transform.scale(
        pygame.image.load("assets/imagens/escritorio/pag1.jpg").convert(), (LARGURA, ALTURA)
    )
    fundo_jogo = pygame.transform.scale(
        pygame.image.load("assets/imagens/escritorio/escritorio.jpg").convert(), (LARGURA, ALTURA)
    )

    relogio = pygame.time.Clock()
    rodando = True
    tela_atual = "INICIO"

    estado = criar_estado_inicial()
    fichas_rodada = list(FICHAS)
    ARQUIVO_RECORDE = "data/recorde.txt"
    recorde = carregar_recorde(ARQUIVO_RECORDE)

    # Botoes (posicoes alinhadas ao layout 800x600)
    btn_jogar = pygame.Rect(275, 420, 250, 52)
    btn_iniciar = pygame.Rect(275, 520, 250, 48)
    btn_reiniciar = pygame.Rect(250, 460, 300, 52)
    btn_facil = pygame.Rect(200, 200, 400, 70)
    btn_medio = pygame.Rect(200, 290, 400, 70)
    btn_dificil = pygame.Rect(200, 380, 400, 70)
    btn_voltar = pygame.Rect(30, 540, 110, 40)

    # Botoes de decisao no jogo (parte inferior, bem alinhados)
    btn_valido = pygame.Rect(60, 500, 210, 55)
    btn_invalido = pygame.Rect(295, 500, 210, 55)
    btn_bloqueado = pygame.Rect(530, 500, 210, 55)

    # Fontes
    fonte_logo = pygame.font.SysFont("Arial", 42, bold=True)
    fonte_titulo = pygame.font.SysFont("Arial", 26, bold=True)
    fonte_subtitulo = pygame.font.SysFont("Arial", 18, bold=True)
    fonte_texto = pygame.font.SysFont("Arial", 16)
    fonte_texto_b = pygame.font.SysFont("Arial", 16, bold=True)
    fonte_botao = pygame.font.SysFont("Arial", 18, bold=True)
    fonte_pequena = pygame.font.SysFont("Arial", 14)
    fonte_timer = pygame.font.SysFont("Arial", 28, bold=True)
    fonte_numero = pygame.font.SysFont("Arial", 22, bold=True)

    def carregar_foto_ficha(ficha, tamanho=(110, 110)):
        caminho = ficha.get("imagem", "")
        if not caminho:
            return None
        try:
            img = pygame.image.load(caminho).convert_alpha()
            return pygame.transform.smoothscale(img, tamanho)
        except (FileNotFoundError, pygame.error):
            return None

    def iniciar_partida(dificuldade):
        nonlocal estado, fichas_rodada, foto_atual, tela_atual
        estado = criar_estado_inicial(dificuldade)
        fichas_rodada = preparar_rodada(FICHAS, dificuldade)
        foto_atual = carregar_foto_ficha(fichas_rodada[0]) if fichas_rodada else None
        tela_atual = "REGRAS"

    foto_atual = carregar_foto_ficha(FICHAS[0]) if FICHAS else None
    mouse_pos = (0, 0)

    def desenhar_fundo_com_overlay(imagem, alpha=180):
        tela.blit(imagem, (0, 0))
        overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        overlay.fill((8, 12, 24, alpha))
        tela.blit(overlay, (0, 0))

    def desenhar_barra_tempo(x, y, largura, altura, restante, limite):
        pygame.draw.rect(tela, (30, 36, 52), (x, y, largura, altura), border_radius=6)
        proporcao = max(0.0, min(1.0, restante / limite)) if limite else 0
        if proporcao > 0.5:
            cor = COR_VÁLIDO
        elif proporcao > 0.25:
            cor = COR_INVÁLIDO
        else:
            cor = COR_BLOQUEADO
        w = int(largura * proporcao)
        if w > 0:
            pygame.draw.rect(tela, cor, (x, y, w, altura), border_radius=6)
        pygame.draw.rect(tela, COR_PAINEL_BORDA, (x, y, largura, altura), 2, border_radius=6)

    # ========== LOOP ==========
    while rodando:
        dt = relogio.tick(60) / 1000.0
        mouse_pos = pygame.mouse.get_pos()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False

            if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                pos = evento.pos

                if tela_atual == "INICIO":
                    if btn_jogar.collidepoint(pos):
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

                elif tela_atual == "REGRAS":
                    if btn_iniciar.collidepoint(pos):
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
                            foto_atual = carregar_foto_ficha(fichas_rodada[estado["indice_ficha"]])
                            estado["tempo_restante"] = float(estado["tempo_limite"])
                        else:
                            if estado["pontos"] > recorde:
                                recorde = estado["pontos"]
                                salvar_recorde(ARQUIVO_RECORDE, recorde)
                            tela_atual = "FINAL"

                elif tela_atual == "FINAL":
                    if btn_reiniciar.collidepoint(pos):
                        estado = criar_estado_inicial()
                        fichas_rodada = list(FICHAS)
                        foto_atual = carregar_foto_ficha(FICHAS[0]) if FICHAS else None
                        tela_atual = "INICIO"

        # Atualiza cronometro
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
                    foto_atual = carregar_foto_ficha(fichas_rodada[estado["indice_ficha"]])
                    estado["tempo_restante"] = float(estado["tempo_limite"])
                else:
                    if estado["pontos"] > recorde:
                        recorde = estado["pontos"]
                        salvar_recorde(ARQUIVO_RECORDE, recorde)
                    tela_atual = "FINAL"

        # ========== DESENHO ==========
        if tela_atual == "INICIO":
            desenhar_fundo_com_overlay(fundo_inicio, 200)

            card = pygame.Rect(140, 90, 520, 400)
            _painel(tela, card, raio=18)

            titulo = fonte_logo.render("Firewall.IA", True, COR_TEXTO)
            tela.blit(titulo, titulo.get_rect(center=(LARGURA // 2, 160)))

            sub = fonte_subtitulo.render("Sistema de triagem e segurança", True, COR_DESTAQUE)
            tela.blit(sub, sub.get_rect(center=(LARGURA // 2, 210)))

            descricao = (
                "Você é a IA responsável por validar cadastros. "
                "Aprove legítimos, rejeite inconsistências e bloqueie hackers."
            )
            _texto_multilinha(tela, descricao, fonte_texto, COR_TEXTO_SUAVE, 180, 250, 440, 24)

            rec_txt = fonte_pequena.render(f"Recorde atual: {recorde} pts", True, COR_TEXTO_SUAVE)
            tela.blit(rec_txt, rec_txt.get_rect(center=(LARGURA // 2, 360)))

            _botao(
                tela, btn_jogar, "JOGAR", fonte_botao, COR_DESTAQUE,
                hover=btn_jogar.collidepoint(mouse_pos),
            )

        elif tela_atual == "DIFICULDADE":
            desenhar_fundo_com_overlay(fundo_jogo, 210)

            titulo = fonte_titulo.render("Escolha a dificuldade", True, COR_TEXTO)
            tela.blit(titulo, titulo.get_rect(center=(LARGURA // 2, 100)))
            dica = fonte_texto.render("Mais difícil = menos tempo e mais fichas", True, COR_TEXTO_SUAVE)
            tela.blit(dica, dica.get_rect(center=(LARGURA // 2, 140)))

            niveis = [
                (btn_facil, "FÁCIL", "15s por ficha  ·  5 fichas", COR_FACIL),
                (btn_medio, "MÉDIO", "10s por ficha  ·  8 fichas", COR_MÉDIO),
                (btn_dificil, "DIFÍCIL", "6s por ficha  ·  até 12 fichas", COR_DIFÍCIL),
            ]
            for rect, nome, desc, cor in niveis:
                hover = rect.collidepoint(mouse_pos)
                _botao(tela, rect, "", fonte_botao, cor, hover=hover)
                t1 = fonte_botao.render(nome, True, (255, 255, 255))
                t2 = fonte_pequena.render(desc, True, (255, 255, 255))
                tela.blit(t1, t1.get_rect(center=(rect.centerx, rect.centery - 12)))
                tela.blit(t2, t2.get_rect(center=(rect.centerx, rect.centery + 14)))

            _botao(
                tela, btn_voltar, "Voltar", fonte_texto_b, (50, 55, 75),
                hover=btn_voltar.collidepoint(mouse_pos),
            )

        elif tela_atual == "REGRAS":
            # Tela de explicacao clara das tres acoes
            tela.fill(COR_FUNDO)

            titulo = fonte_titulo.render("Como decidir cada ficha", True, COR_TEXTO)
            tela.blit(titulo, titulo.get_rect(center=(LARGURA // 2, 36)))

            dif_label = estado["dificuldade"].capitalize()
            info = fonte_pequena.render(
                f"Dificuldade: {dif_label}  ·  Tempo: {estado['tempo_limite']}s por ficha",
                True,
                COR_TEXTO_SUAVE,
            )
            tela.blit(info, info.get_rect(center=(LARGURA // 2, 68)))

            cards = [
                {
                    "rect": pygame.Rect(30, 100, 230, 280),
                    "cor": COR_VÁLIDO,
                    "titulo": "VÁLIDO",
                    "linhas": [
                        "Use quando os dados",
                        "estiverem corretos e",
                        "coerentes:",
                        "",
                        "• Nome de pessoa real",
                        "• Idade numérica",
                        "  razoável",
                        "• CEP no formato",
                        "  brasileiro",
                    ],
                },
                {
                    "rect": pygame.Rect(285, 100, 230, 280),
                    "cor": COR_INVÁLIDO,
                    "titulo": "INVÁLIDO",
                    "linhas": [
                        "Use quando houver",
                        "erro ou inconsistência:",
                        "",
                        "• Número no lugar",
                        "  do nome",
                        "• Campos trocados",
                        "• País no CEP",
                        "• Dados sem sentido",
                        "  (sem ser código)",
                    ],
                },
                {
                    "rect": pygame.Rect(540, 100, 230, 280),
                    "cor": COR_BLOQUEADO,
                    "titulo": "BLOQUEADO",
                    "linhas": [
                        "Use só em ataque",
                        "de hacker:",
                        "",
                        "• Código no campo",
                        "  (if true, return...)",
                        "• Buffer overflow",
                        "• Strings de sistema",
                        "• Tentativa clara",
                        "  de invasão",
                    ],
                },
            ]

            for c in cards:
                _painel(tela, c["rect"], raio=14)
                faixa = pygame.Rect(c["rect"].x + 8, c["rect"].y + 8, c["rect"].width - 16, 36)
                pygame.draw.rect(tela, c["cor"], faixa, border_radius=8)
                tit = fonte_botao.render(c["titulo"], True, (255, 255, 255))
                tela.blit(tit, tit.get_rect(center=faixa.center))

                y = c["rect"].y + 58
                for linha in c["linhas"]:
                    if linha == "":
                        y += 10
                        continue
                    cor_l = COR_TEXTO if not linha.startswith("•") else COR_TEXTO_SUAVE
                    tela.blit(fonte_texto.render(linha, True, cor_l), (c["rect"].x + 16, y))
                    y += 20

            alerta = fonte_pequena.render(
                "Atenção: aceitar um hacker (Válido em ficha de hacker) zera seus pontos.",
                True,
                COR_BLOQUEADO,
            )
            tela.blit(alerta, alerta.get_rect(center=(LARGURA // 2, 405)))

            dica_tempo = fonte_pequena.render(
                "Se o tempo acabar em um hacker, também conta como invasão.",
                True,
                COR_TEXTO_SUAVE,
            )
            tela.blit(dica_tempo, dica_tempo.get_rect(center=(LARGURA // 2, 430)))

            resumo = pygame.Rect(80, 455, 640, 50)
            _painel(tela, resumo, cor=(18, 24, 38), raio=10)
            rtxt = fonte_texto_b.render(
                "Resumo:  Válido = liberar  ·  Inválido = rejeitar erro  ·  Bloqueado = barrar hacker",
                True,
                COR_TEXTO,
            )
            tela.blit(rtxt, rtxt.get_rect(center=resumo.center))

            _botao(
                tela, btn_iniciar, "COMEÇAR PARTIDA", fonte_botao, COR_DESTAQUE,
                hover=btn_iniciar.collidepoint(mouse_pos),
            )

        elif tela_atual == "JOGO":
            desenhar_fundo_com_overlay(fundo_jogo, 195)

            # HUD superior
            hud = pygame.Rect(20, 16, 760, 58)
            _painel(tela, hud, raio=12)

            pts = fonte_numero.render(f"{estado['pontos']} pts", True, COR_TEXTO)
            tela.blit(pts, (40, 30))

            prog = fonte_texto_b.render(
                f"Ficha {estado['indice_ficha'] + 1} / {len(fichas_rodada)}",
                True,
                COR_TEXTO_SUAVE,
            )
            tela.blit(prog, (180, 34))

            dif = fonte_pequena.render(
                estado["dificuldade"].capitalize(), True, COR_TEXTO_SUAVE
            )
            tela.blit(dif, (360, 36))

            tempo_int = max(0, int(estado["tempo_restante"]) + (1 if estado["tempo_restante"] > 0 else 0))
            if estado["tempo_restante"] <= 3:
                cor_t = COR_BLOQUEADO
            elif estado["tempo_restante"] <= 6:
                cor_t = COR_INVÁLIDO
            else:
                cor_t = COR_TEXTO
            t_render = fonte_timer.render(f"{tempo_int}s", True, cor_t)
            tela.blit(t_render, (680, 24))
            desenhar_barra_tempo(520, 48, 150, 12, estado["tempo_restante"], estado["tempo_limite"])

            # Painel da ficha (centro)
            if estado["indice_ficha"] < len(fichas_rodada):
                ficha = fichas_rodada[estado["indice_ficha"]]
                card = pygame.Rect(160, 95, 480, 370)
                _painel(tela, card, raio=16)

                cab = pygame.Rect(180, 112, 440, 36)
                pygame.draw.rect(tela, (32, 42, 64), cab, border_radius=8)
                cab_txt = fonte_subtitulo.render("Ficha de Cadastro", True, COR_TEXTO)
                tela.blit(cab_txt, cab_txt.get_rect(center=cab.center))

                if foto_atual:
                    foto_rect = foto_atual.get_rect(center=(LARGURA // 2, 200))
                    moldura = foto_rect.inflate(8, 8)
                    pygame.draw.rect(tela, COR_PAINEL_BORDA, moldura, border_radius=8)
                    tela.blit(foto_atual, foto_rect)

                y_dados = 270
                for label, valor in [
                    ("NOME", ficha["nome"]),
                    ("IDADE", ficha["idade"]),
                    ("CEP", ficha["cep"]),
                ]:
                    lbl = fonte_pequena.render(label, True, COR_DESTAQUE)
                    tela.blit(lbl, (200, y_dados))
                    _texto_multilinha(
                        tela, str(valor), fonte_texto_b, COR_TEXTO, 200, y_dados + 18, 400, 20
                    )
                    y_dados += 55

            # Botoes de acao
            _botao(
                tela, btn_valido, "VÁLIDO", fonte_botao, COR_VÁLIDO,
                hover=btn_valido.collidepoint(mouse_pos),
            )
            _botao(
                tela, btn_invalido, "INVÁLIDO", fonte_botao, COR_INVÁLIDO,
                hover=btn_invalido.collidepoint(mouse_pos),
            )
            _botao(
                tela, btn_bloqueado, "BLOQUEADO", fonte_botao, COR_BLOQUEADO,
                hover=btn_bloqueado.collidepoint(mouse_pos),
            )

        elif tela_atual == "FINAL":
            tela.fill(COR_FUNDO)

            card = pygame.Rect(120, 100, 560, 380)
            _painel(tela, card, raio=18)

            if estado["houve_invasao"]:
                cor_msg = COR_BLOQUEADO
                icone = "!"
            elif estado["houve_erro"]:
                cor_msg = COR_INVÁLIDO
                icone = "..."
            else:
                cor_msg = COR_VÁLIDO
                icone = "OK"

            pygame.draw.circle(tela, cor_msg, (LARGURA // 2, 170), 36)
            ic = fonte_subtitulo.render(icone, True, (255, 255, 255))
            tela.blit(ic, ic.get_rect(center=(LARGURA // 2, 170)))

            mensagem = obter_mensagem_final(estado["houve_invasao"], estado["houve_erro"])
            _texto_multilinha(
                tela, mensagem, fonte_subtitulo, cor_msg, 160, 230, 480, 26
            )

            placar = fonte_numero.render(
                f"{estado['pontos']} pontos", True, COR_TEXTO
            )
            tela.blit(placar, placar.get_rect(center=(LARGURA // 2, 320)))

            extra = fonte_texto.render(
                f"Recorde: {recorde}  ·  {estado['dificuldade'].capitalize()}",
                True,
                COR_TEXTO_SUAVE,
            )
            tela.blit(extra, extra.get_rect(center=(LARGURA // 2, 360)))

            _botao(
                tela, btn_reiniciar, "JOGAR NOVAMENTE", fonte_botao, COR_DESTAQUE,
                hover=btn_reiniciar.collidepoint(mouse_pos),
            )

        pygame.display.flip()

    pygame.quit()
    sys.exit()
