# jogo.py
# Loop principal do jogo Firewall.IA
# Telas: INICIO -> DIFICULDADE -> REGRAS -> JOGO -> FINAL
# Inclui cronômetro por ficha e seleção de dificuldade.

import sys
import pygame

from .fichas import FICHAS
from .funcoes import (
    avaliar_escolha,
    obter_mensagem_final,
    preparar_rodada,
    verificar_tempo_esgotado,
)
from .dados import criar_estado_inicial, salvar_recorde, carregar_recorde, CONFIG_DIFICULDADE


def executar_jogo():
    """Ponto de entrada do loop principal do jogo."""
    pygame.init()

    # ---------- CONFIGURAÇÃO DA JANELA ----------
    LARGURA, ALTURA = 800, 600
    tela = pygame.display.set_mode((LARGURA, ALTURA))
    pygame.display.set_caption("Firewall.IA")

    # ---------- CARREGAR IMAGENS DE FUNDO ----------
    fundo_inicio = pygame.transform.scale(
        pygame.image.load("assets/imagens/escritorio/pag1.jpg").convert(),
        (LARGURA, ALTURA),
    )
    fundo_regras = pygame.transform.scale(
        pygame.image.load("assets/imagens/escritorio/pag2.jpg").convert(),
        (LARGURA, ALTURA),
    )
    fundo_jogo = pygame.transform.scale(
        pygame.image.load("assets/imagens/escritorio/escritorio.jpg").convert(),
        (LARGURA, ALTURA),
    )

    relogio = pygame.time.Clock()
    rodando = True
    # Estados possíveis: INICIO, DIFICULDADE, REGRAS, JOGO, FINAL
    tela_atual = "INICIO"

    # Estado da partida (será recriado ao escolher dificuldade)
    estado = criar_estado_inicial()
    fichas_rodada = list(FICHAS)  # lista usada na partida atual
    ARQUIVO_RECORDE = "data/recorde.txt"
    recorde = carregar_recorde(ARQUIVO_RECORDE)

    # ---------- BOTÕES CLICÁVEIS ----------
    btn_jogar = pygame.Rect(255, 372, 195, 45)
    btn_iniciar = pygame.Rect(255, 375, 195, 45)
    btn_valido = pygame.Rect(125, 380, 215, 35)
    btn_invalido = pygame.Rect(130, 430, 215, 35)
    btn_bloqueado = pygame.Rect(140, 480, 215, 35)
    btn_reiniciar = pygame.Rect(280, 400, 240, 45)

    # Botões de dificuldade (tela DIFICULDADE)
    btn_facil = pygame.Rect(250, 220, 300, 55)
    btn_medio = pygame.Rect(250, 295, 300, 55)
    btn_dificil = pygame.Rect(250, 370, 300, 55)
    btn_voltar = pygame.Rect(30, 530, 120, 40)

    # Fontes
    fonte_titulo = pygame.font.SysFont("Arial", 22, bold=True)
    fonte_texto = pygame.font.SysFont("Arial", 18, bold=True)
    fonte_botao = pygame.font.SysFont("Arial", 20, bold=True)
    fonte_grande = pygame.font.SysFont("Arial", 28, bold=True)
    fonte_timer = pygame.font.SysFont("Arial", 26, bold=True)

    def carregar_foto_ficha(ficha):
        """Carrega e redimensiona a imagem do personagem da ficha."""
        caminho = ficha.get("imagem", "")
        if caminho:
            try:
                img = pygame.image.load(caminho).convert_alpha()
                return pygame.transform.scale(img, (80, 80))
            except (FileNotFoundError, pygame.error):
                return None
        return None

    def desenhar_texto_quebrado(superficie, texto, fonte, cor, x, y, largura_maxima):
        """Quebra o texto em linhas se o nome for muito longo para a prancheta."""
        palavras = texto.split(" ")
        linhas = []
        linha_atual = ""

        for palavra in palavras:
            teste = f"{linha_atual} {palavra}".strip()
            if fonte.size(teste)[0] <= largura_maxima:
                linha_atual = teste
            else:
                if linha_atual:
                    linhas.append(linha_atual)
                linha_atual = palavra
        if linha_atual:
            linhas.append(linha_atual)

        for i, linha in enumerate(linhas):
            render = fonte.render(linha, True, cor)
            superficie.blit(render, (x, y + i * 22))

        return len(linhas)

    def desenhar_barra_tempo(superficie, tempo_restante, tempo_limite, x, y, largura, altura):
        """Desenha uma barra de progresso do tempo restante da ficha."""
        # Fundo da barra
        pygame.draw.rect(superficie, (40, 40, 50), (x, y, largura, altura), border_radius=4)
        # Proporção restante (0 a 1)
        proporcao = max(0.0, min(1.0, tempo_restante / tempo_limite))
        largura_preenchida = int(largura * proporcao)
        # Cor: verde -> amarelo -> vermelho conforme o tempo diminui
        if proporcao > 0.5:
            cor = (80, 200, 100)
        elif proporcao > 0.25:
            cor = (230, 180, 40)
        else:
            cor = (220, 60, 60)
        if largura_preenchida > 0:
            pygame.draw.rect(
                superficie, cor, (x, y, largura_preenchida, altura), border_radius=4
            )
        # Borda
        pygame.draw.rect(superficie, (200, 200, 220), (x, y, largura, altura), 2, border_radius=4)

    def iniciar_partida(dificuldade):
        """Prepara estado, embaralha fichas e carrega a primeira foto."""
        nonlocal estado, fichas_rodada, foto_atual, tela_atual
        estado = criar_estado_inicial(dificuldade)
        fichas_rodada = preparar_rodada(FICHAS, dificuldade)
        if fichas_rodada:
            foto_atual = carregar_foto_ficha(fichas_rodada[0])
        else:
            foto_atual = None
        tela_atual = "REGRAS"

    foto_atual = carregar_foto_ficha(FICHAS[0]) if FICHAS else None

    # ========== LOOP PRINCIPAL ==========
    while rodando:
        dt = relogio.tick(60) / 1000.0  # segundos desde o último frame

        # ----- EVENTOS -----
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
                        # Garante que o tempo começa contando ao entrar no jogo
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
                        # Avança para a próxima ficha ou termina a rodada
                        estado["indice_ficha"] += 1
                        if estado["indice_ficha"] < len(fichas_rodada):
                            foto_atual = carregar_foto_ficha(
                                fichas_rodada[estado["indice_ficha"]]
                            )
                            # Reinicia o cronômetro para a nova ficha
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

        # ----- ATUALIZAÇÃO DO TEMPO (só na tela JOGO) -----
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
                # Avança automaticamente quando o tempo acaba
                estado["indice_ficha"] += 1
                if estado["indice_ficha"] < len(fichas_rodada):
                    foto_atual = carregar_foto_ficha(
                        fichas_rodada[estado["indice_ficha"]]
                    )
                    estado["tempo_restante"] = float(estado["tempo_limite"])
                else:
                    if estado["pontos"] > recorde:
                        recorde = estado["pontos"]
                        salvar_recorde(ARQUIVO_RECORDE, recorde)
                    tela_atual = "FINAL"

        # ----- DESENHO DAS TELAS -----
        if tela_atual == "INICIO":
            tela.blit(fundo_inicio, (0, 0))
            txt_jogar = fonte_botao.render("JOGAR", True, (0, 0, 0))
            tela.blit(txt_jogar, txt_jogar.get_rect(center=btn_jogar.center))

        elif tela_atual == "DIFICULDADE":
            # Fundo escuro semi-transparente sobre o escritório
            tela.blit(fundo_jogo, (0, 0))
            overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
            overlay.fill((15, 20, 35, 210))
            tela.blit(overlay, (0, 0))

            titulo = fonte_grande.render("Escolha a dificuldade", True, (255, 255, 255))
            tela.blit(titulo, titulo.get_rect(center=(LARGURA // 2, 140)))

            # Descrições dos níveis
            descricoes = {
                "facil": "Fácil  ·  15s por ficha  ·  5 fichas",
                "medio": "Médio  ·  10s por ficha  ·  8 fichas",
                "dificil": "Difícil  ·  6s por ficha  ·  12 fichas",
            }
            botoes = [
                (btn_facil, "facil", (70, 160, 90)),
                (btn_medio, "medio", (200, 160, 50)),
                (btn_dificil, "dificil", (180, 60, 60)),
            ]
            for rect, chave, cor in botoes:
                pygame.draw.rect(tela, cor, rect, border_radius=10)
                pygame.draw.rect(tela, (255, 255, 255), rect, 2, border_radius=10)
                txt = fonte_botao.render(descricoes[chave], True, (255, 255, 255))
                tela.blit(txt, txt.get_rect(center=rect.center))

            # Botão voltar
            pygame.draw.rect(tela, (80, 80, 100), btn_voltar, border_radius=6)
            txt_voltar = fonte_texto.render("Voltar", True, (255, 255, 255))
            tela.blit(txt_voltar, txt_voltar.get_rect(center=btn_voltar.center))

        elif tela_atual == "REGRAS":
            tela.blit(fundo_regras, (0, 0))
            txt_iniciar = fonte_botao.render("INICIAR", True, (0, 0, 0))
            tela.blit(txt_iniciar, txt_iniciar.get_rect(center=btn_iniciar.center))

            # Indicação da dificuldade escolhida
            nome_dif = estado["dificuldade"].capitalize()
            txt_dif = fonte_texto.render(
                f"Dificuldade: {nome_dif}  |  Tempo: {estado['tempo_limite']}s",
                True,
                (255, 255, 255),
            )
            tela.blit(txt_dif, (20, 20))

        elif tela_atual == "JOGO":
            tela.blit(fundo_jogo, (0, 0))

            if estado["indice_ficha"] < len(fichas_rodada):
                ficha_atual = fichas_rodada[estado["indice_ficha"]]

                # Textos em cima dos botões da imagem de fundo
                txt_valido = fonte_botao.render("VÁLIDO", True, (0, 0, 0))
                tela.blit(txt_valido, txt_valido.get_rect(center=btn_valido.center))
                txt_invalido = fonte_botao.render("INVÁLIDO", True, (0, 0, 0))
                tela.blit(txt_invalido, txt_invalido.get_rect(center=btn_invalido.center))
                txt_bloqueado = fonte_botao.render("BLOQUEADO", True, (0, 0, 0))
                tela.blit(txt_bloqueado, txt_bloqueado.get_rect(center=btn_bloqueado.center))

                # Título e foto na prancheta
                txt_cabecalho = fonte_titulo.render("Ficha de Cadastro", True, (0, 0, 0))
                tela.blit(txt_cabecalho, (275, 78))

                if foto_atual:
                    tela.blit(foto_atual, (275, 110))

                # Dados do usuário
                linhas_nome = desenhar_texto_quebrado(
                    tela,
                    f"NOME: {ficha_atual['nome']}",
                    fonte_texto,
                    (0, 0, 0),
                    275,
                    200,
                    260,
                )
                deslocamento_y = 200 + (linhas_nome * 24) + 5
                txt_idade = fonte_texto.render(
                    f"IDADE: {ficha_atual['idade']}", True, (0, 0, 0)
                )
                txt_cep = fonte_texto.render(
                    f"CEP: {ficha_atual['cep']}", True, (0, 0, 0)
                )
                tela.blit(txt_idade, (275, deslocamento_y))
                tela.blit(txt_cep, (275, deslocamento_y + 28))

                # Placar e progresso
                txt_pontos = fonte_texto.render(
                    f"Pontos: {estado['pontos']}", True, (255, 255, 255)
                )
                txt_progresso = fonte_texto.render(
                    f"Ficha: {estado['indice_ficha'] + 1}/{len(fichas_rodada)}",
                    True,
                    (255, 255, 255),
                )
                tela.blit(txt_pontos, (20, 20))
                tela.blit(txt_progresso, (20, 45))

                # Cronômetro numérico + barra
                tempo_int = max(0, int(estado["tempo_restante"]) + 1)
                cor_timer = (255, 255, 255)
                if estado["tempo_restante"] <= 3:
                    cor_timer = (255, 80, 80)
                elif estado["tempo_restante"] <= 6:
                    cor_timer = (255, 200, 80)
                txt_timer = fonte_timer.render(f"{tempo_int}s", True, cor_timer)
                tela.blit(txt_timer, (LARGURA - 80, 18))

                desenhar_barra_tempo(
                    tela,
                    estado["tempo_restante"],
                    estado["tempo_limite"],
                    LARGURA - 220,
                    55,
                    190,
                    14,
                )

        elif tela_atual == "FINAL":
            tela.fill((25, 30, 45))
            mensagem = obter_mensagem_final(
                estado["houve_invasao"], estado["houve_erro"]
            )

            # Cor da mensagem conforme o resultado
            if estado["houve_invasao"]:
                cor_msg = (255, 90, 90)
            elif estado["houve_erro"]:
                cor_msg = (255, 200, 80)
            else:
                cor_msg = (100, 230, 140)

            txt_fim = fonte_titulo.render(mensagem, True, cor_msg)
            txt_placar = fonte_texto.render(
                f"Pontuação final: {estado['pontos']}  |  Recorde: {recorde}",
                True,
                (200, 220, 255),
            )
            txt_dif = fonte_texto.render(
                f"Dificuldade: {estado['dificuldade'].capitalize()}",
                True,
                (180, 190, 210),
            )

            tela.blit(txt_fim, txt_fim.get_rect(center=(LARGURA // 2, 200)))
            tela.blit(txt_placar, txt_placar.get_rect(center=(LARGURA // 2, 270)))
            tela.blit(txt_dif, txt_dif.get_rect(center=(LARGURA // 2, 310)))

            pygame.draw.rect(tela, (80, 180, 90), btn_reiniciar, border_radius=8)
            txt_reiniciar = fonte_botao.render("JOGAR NOVAMENTE", True, (0, 0, 0))
            tela.blit(txt_reiniciar, txt_reiniciar.get_rect(center=btn_reiniciar.center))

        pygame.display.flip()

    pygame.quit()
    sys.exit()
