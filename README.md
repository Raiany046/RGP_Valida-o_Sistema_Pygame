# Firewall.IA

Projeto final da disciplina de Introdução a Algoritmos/Programação, desenvolvido com Python e Pygame.

Jogo de triagem e segurança em que o jogador atua como uma IA responsável por validar fichas de cadastro, rejeitar inconsistências e bloquear tentativas de invasão de hackers.

## Integrantes do grupo

- Raiany Morais
- Charles Oliveira
- Sávio José Salomão

## Estrutura do projeto

- `main.py`: ponto de entrada da aplicação.
- `src/`: código-fonte principal do jogo (loop, regras, sprites e dados).
  - `jogo.py`: loop principal, telas e eventos.
  - `funcoes.py`: regras de pontuação, tempo, embaralhamento e validação.
  - `dados.py`: estado inicial, configuração de dificuldades e recorde.
  - `fichas.py`: lista de fichas de cadastro.
  - `config.py`: constantes de tela e caminhos.
  - `sprites.py`: utilitário de recorte de spritesheet.
- `assets/`: imagens, fontes e sons.
- `data/`: arquivos persistentes (recorde).
- `tests/`: testes unitários com `pytest`.
- `docs/`: documentação do projeto, incluindo proposta inicial.

## Descrição do jogo

O jogador assume o papel de uma IA de segurança e triagem. Em cada partida ele analisa fichas de identidade em tempo real e deve:

- **Aprovar** fichas legítimas (dados coerentes de nome, idade e CEP).
- **Rejeitar** fichas com dados inconsistentes ou mal preenchidos.
- **Bloquear** tentativas de ataque de hackers (campos contendo código ou valores claramente maliciosos).

O objetivo é proteger o sistema até o fim da rodada, acumulando pontos pelos acertos e evitando liberar qualquer hacker.

### Níveis de dificuldade

| Nível   | Tempo por ficha | Quantidade de fichas |
|---------|-----------------|----------------------|
| Fácil   | 15 segundos     | 5                    |
| Médio   | 10 segundos     | 8                    |
| Difícil | 6 segundos      | 12 (máximo disponível)|

As fichas são embaralhadas a cada partida. Se o tempo de uma ficha chegar a zero sem decisão do jogador:

- Em ficha de **hacker**: conta como invasão (pontos zerados).
- Em qualquer outra: marca erro (partida continua, mas impede resultado "perfeito").

## Objetivo do jogador

Validar corretamente as fichas: aprovar legítimas, invalidar as com erros e bloquear hackers, sem deixar o sistema ser invadido.

## Regras do jogo

- O jogador escolhe entre três opções: **Válido**, **Inválido** e **Bloqueado**.
- Cada acerto correto vale **+10 pontos**.
- Se o jogador **aceitar um hacker** (escolher Válido em ficha de hacker), ocorre **invasão**: pontos da partida são zerados.
- Erros simples (classificar incorretamente uma ficha válida ou inválida) **não** zeram os pontos, mas impedem a mensagem de desempenho perfeito.
- Se o **tempo** de uma ficha acabar:
  - Hacker → invasão.
  - Outras → erro.
- A partida termina quando todas as fichas da rodada forem avaliadas (ou o tempo for esgotado nelas).
- Antes de começar, o jogador escolhe a dificuldade e vê a tela de regras.

### Mensagens finais

- **Perfeito:** "Você protegeu o sistema e validou da maneira correta"
- **Com erros (sem invasão):** "Você protegeu o sistema, porém não validou da forma correta"
- **Invasão:** "VOCÊ DEIXOU O SISTEMA SER INVADIDO"

## Controles

- **Mouse:** clique nos botões das telas (Jogar, dificuldade, Iniciar, Válido / Inválido / Bloqueado, Jogar novamente).
- Não há controles de teclado obrigatórios na versão atual; a interação principal é por clique.

## Como executar o projeto

### 1. Dependências

```bash
pip install -r requirements.txt
```

### 2. Executar o jogo

A partir da pasta raiz do projeto:

```bash
python main.py
```

### 3. Executar os testes

```bash
python -m pytest
```

## Decisões técnicas

- Lógica de regras isolada em `funcoes.py` (avaliação de escolha, tempo esgotado, preparação de rodada).
- Estado da partida e configuração de dificuldades em `dados.py`.
- Fichas em lista de dicionários (`fichas.py`), embaralhadas e limitadas por dificuldade a cada partida.
- Cronômetro por ficha com barra visual e cores (verde → amarelo → vermelho).
- Recorde salvo em `data/recorde.txt`.
- Código comentado nas partes principais das regras e do fluxo de telas.

## Checklist mínimo para entrega

- [x] Preencher este README com nome final, descrição real, regras e controles do jogo.
- [x] Atualizar `docs/proposta.MD` com a proposta do grupo.
- [x] Garantir que o jogo executa com `python main.py`.
- [x] Garantir que os testes passam com `pytest`.
