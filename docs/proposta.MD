# Proposta Inicial do Jogo

Este documento apresenta a proposta do grupo para o projeto final com **Python e Pygame**.

## 1. Nome provisório do jogo

**Nome:**

> Firewall.IA

## 2. Integrantes do grupo

- Nome 1: Raiany Morais
- Nome 2: Sávio José Salomão
- Nome 3: Charles Oliveira

## 3. Tema escolhido

**Tema:**

> Inteligência Artificial no Cotidiano: Confiabilidade de sistemas inteligentes, segurança e análise crítica de dados.

**Como esse tema se relaciona com o jogo?**

> O jogador assume o papel de uma IA responsável por validar cadastros de usuários. O tema define diretamente as regras e os desafios da partida: o jogador precisa analisar criticamente cada ficha para diferenciar usuários legítimos, erros simples de preenchimento e tentativas maliciosas de invasão por código, garantindo a confiabilidade e a segurança do sistema sem bloquear injustamente pessoas comuns.

## 4. Tipo de jogo

**Tipo escolhido:**

> RPG de decisão e triagem (perguntas, respostas e análise de fichas).

## 5. Descrição geral do jogo

**Descrição:**

> Antes de iniciar a partida, o jogador escolhe o nível de dificuldade (Fácil, Médio ou Difícil) e vê uma tela com as regras de validação. Durante o jogo, aparecem fichas cadastrais (nome, idade e CEP) junto com três opções: Válido, Inválido e Bloqueado. Há um cronômetro por ficha (tempo definido pela dificuldade). O jogador analisa os dados e toma a decisão; as fichas são embaralhadas e a quantidade varia conforme o nível. Ao final, uma tela mostra o desempenho e a pontuação, com recorde persistente.

## 6. Objetivo do jogador

**Objetivo:**

> O jogador trabalha como uma IA, validando sistemas de fichas de identidade. Seu objetivo é validar fichas corretas, invalidar fichas com dados errados e bloquear hackers que tentarem invadir o sistema, dentro do tempo limite de cada ficha.

## 7. Regras principais

- O jogador escolhe entre três opções: válido, inválido e bloqueado.
- Cada acerto correto soma pontos; aceitar um hacker zera os pontos da partida (invasão).
- Erros simples não zeram os pontos, mas impedem o resultado “perfeito”.
- Existe tempo limite por ficha (15s / 10s / 6s conforme a dificuldade). Se o tempo acabar em ficha de hacker, conta como invasão; caso contrário, marca erro.
- A quantidade de fichas da rodada depende da dificuldade (5 / 8 / até 12).
- As fichas são embaralhadas a cada partida.
- A partida termina quando todas as fichas da rodada forem avaliadas.

## 8. Condição de vitória

**Condição de vitória:**

> Concluir a análise de todas as fichas da partida sem permitir que nenhum hacker invada o sistema. Se todas as fichas forem classificadas corretamente, o jogador recebe a mensagem: "Você protegeu o sistema e validou da maneira correta". Caso proteja o sistema contra hackers, mas tenha aprovado fichas com erros simples, recebe: "Você protegeu o sistema, porém não validou da forma correta".

## 9. Condição de derrota ou encerramento

**Condição de derrota ou encerramento:**

> A partida é encerrada quando todos os casos da rodada forem avaliados (ou o tempo esgotado neles). Se o jogador tiver validado a ficha de algum hacker (ou deixado o tempo acabar em um hacker), ocorre falha de segurança, os pontos são zerados e a tela final exibe: "VOCÊ DEIXOU O SISTEMA SER INVADIDO".

## 10. Elementos previstos no jogo

- **Personagem ou elemento principal:** Sistema de Inteligência Artificial de validação (decisão controlada pelo jogador).
- **Obstáculos ou desafios:** Fichas com dados inconsistentes e fichas maliciosas (código de hackers); pressão de tempo por ficha.
- **Itens ou objetos de interação:** Fichas cadastrais e botões de escolha (Válido, Inválido e Bloqueado).
- **Pontuação, vidas, tempo ou progresso:** Pontuação por acertos, cronômetro por ficha, contador de progresso e três níveis de dificuldade.

## 11. Controles previstos

**Controles:**

> Interação principal por mouse: clique nos botões das telas (Jogar, escolha de dificuldade, Iniciar, Válido / Inválido / Bloqueado, Jogar novamente).

## 12. Principais dificuldades esperadas

- Dificuldade 1: Organizar a interface gráfica e o alinhamento dos textos das fichas e botões de forma clara no Pygame.
- Dificuldade 2: Estruturar a leitura dos casos usando listas e dicionários.
- Dificuldade 3: Implementar os testes unitários das funções de validação e a lógica de tempo/dificuldade.

## 13. Escopo mínimo para a entrega final

**Escopo mínimo:**

> Tela inicial, seleção de dificuldade, tela de regras, tela principal com sequência de fichas (embaralhadas e limitadas pela dificuldade), cronômetro por ficha, controles por mouse para Válido / Inválido / Bloqueado, cálculo de pontuação, tela final com uma das três mensagens de resultado e gravação de recorde.

## 14. Possíveis melhorias, caso haja tempo

- Melhoria 1: Adicionar efeitos sonoros para acertos, erros e alerta de invasão hacker.
- Melhoria 2: Expandir o sistema de ranking (lista de melhores pontuações).
- Melhoria 3: Mais fichas e variações de dificuldade com dados mais sutis.
