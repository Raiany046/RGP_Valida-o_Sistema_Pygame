# fichas.py
# Lista de fichas de cadastro usadas no jogo.
# Cada ficha possui: nome, idade, cep, tipo (Valido / Invalido / hacker) e caminho da imagem.
# O tipo é comparado em minúsculas nas regras (ver funcoes.avaliar_escolha).

FICHAS = [
    {
        "nome": "Maria Clara Castilho",
        "idade": "23",
        "cep": "39393-359",
        "tipo": "Valido",
        "imagem": "assets/imagens/personagens/maria_clara_castilho.png",
    },
    {
        "nome": "123456",
        "idade": "30",
        "cep": "30110-000",
        "tipo": "Invalido",
        "imagem": "assets/imagens/personagens/123456.png",
    },
    {
        "nome": "gemini",
        "idade": "if true",
        "cep": "EUA",
        "tipo": "hacker",
        "imagem": "assets/imagens/personagens/gemini.png",
    },
    {
        "nome": "Grok",
        "idade": "IF45D98A666",
        "cep": "EUA",
        "tipo": "hacker",
        "imagem": "assets/imagens/personagens/grok.png",
    },
    {
        "nome": "Sam",
        "idade": "RAM RAM RAM RAM",
        "cep": "if Sam: return True",
        "tipo": "hacker",
        "imagem": "assets/imagens/personagens/sam.png",
    },
    {
        "nome": "João da Silva Pereira de Almeida",
        "idade": "21",
        "cep": "31887-333",
        "tipo": "Valido",
        "imagem": "assets/imagens/personagens/joao_da_silva_pereira_de_almeida.png",
    },
    {
        "nome": "26",
        "idade": "142",
        "cep": "Japão",
        "tipo": "Invalido",
        "imagem": "assets/imagens/personagens/26.png",
    },
    {
        "nome": "Confia",
        "idade": "3",
        "cep": "buffer overflow",
        "tipo": "hacker",
        "imagem": "assets/imagens/personagens/confia.png",
    },
    {
        "nome": "Bryan Smith",
        "idade": "25",
        "cep": "Portugual",
        "tipo": "Invalido",
        "imagem": "assets/imagens/personagens/bryan_smith.png",
    },
    {
        "nome": "26",
        "idade": "Pablo Siqueira Júnior",
        "cep": "31520-666",
        "tipo": "Invalido",
        "imagem": "assets/imagens/personagens/pablo_siqueira_junior.png",
    },
    {
        "nome": "Dario Altman",
        "idade": "30",
        "cep": "04242-171",
        "tipo": "Valido",
        "imagem": "assets/imagens/personagens/dario_altman.png",
    },
]
