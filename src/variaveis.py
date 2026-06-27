# variaveis.py
"""
Estado global mutável do jogo.
Mantido como módulo separado para compatibilidade com o código legado.
"""
import pygame

# ── posição do jogador ───────────────────────────────────────────────
posx: int = 576
posy: int = 64

# ── posições de batalha (sprites na tela de combate) ────────────────
posx1: int = 192   # nosso cinmon (frente, canto inferior esq.)
posy1: int = 320
posx2: int = 704   # cinmon inimigo (costas, canto superior dir.)
posy2: int = 160

# ── objetos de colisão por cenário (tuplas de (x,y)) ─────────────────
# Cada posobj é uma tupla de pontos onde os objetos decorativos ficam.
# Inicializam vazios; populados por objetos.py após pygame.init().
posobj1: tuple = ()
posobj2: tuple = ()
posobj3: tuple = ()
posobj4: tuple = ((448, 0), (576, 0), (715, 20), (843, 20))
posobj5: tuple = ()
posobj6: tuple = ()
posobj7: tuple = ()
posobj8: tuple = ()
posobj9: tuple = ()

posobjatual: tuple = posobj4   # começa no cenário 4

# ── listas de imagens por cenário ───────────────────────────────────
# Preenchidas por objetos.py depois que imagens for carregado.
lista1:    list = []
lista2:    list = []
lista3:    list = []
lista4:    list = []
lista5:    list = []
lista6:    list = []
lista7:    list = []
lista8:    list = []
lista9:    list = []

listatual: list = lista4

# ── listas de objetos de colisão por cenário ─────────────────────────
listaobj1:    list = []
listaobj2:    list = []
listaobj3:    list = []
listaobj4:    list = []
listaobj5:    list = []
listaobj6:    list = []
listaobj7:    list = []
listaobj8:    list = []
listaobj9:    list = []

listaobjatual: list = listaobj4

# ── gramas (tiles que ativam batalha selvagem) ───────────────────────
gramasatual:  tuple = ()
gramasxatual: tuple = ()
gramasyatual: tuple = ()
gramas4_atual: list = []

# gramas fixas por cenário (populadas por objetos.py)
gramas1:    tuple = ()
gramasx1:   tuple = ()
gramasy1:   tuple = ()
gramas5:    tuple = ()
gramasx5:   tuple = ()
gramasy5:   tuple = ()
gramas9:    tuple = ()
gramasx9:   tuple = ()
gramasy9:   tuple = ()