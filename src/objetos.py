# objetos.py
"""
Retângulos de colisão, portais e objetos decorativos por cenário.
Populados após pygame.init() e imagens.carregar().
"""
import pygame
import variaveis
import imagens

# ── Retângulos do player (hitbox) ────────────────────────────────────
# player4 = hitbox usada no cenário 4 (lab do Iyoda)
player4 = [
    pygame.Rect(0,   0,   1024, 16),   # topo
    pygame.Rect(0,   496,  1024, 16),   # base
    pygame.Rect(0,   0,    16,  512),   # esquerda
    pygame.Rect(1008, 0,   16,  512),   # direita
    # bancadas do lab
    pygame.Rect(192, 128, 256, 48),
    pygame.Rect(576, 128, 256, 48),
    pygame.Rect(192, 320, 256, 48),
    pygame.Rect(576, 320, 256, 48),
]

# ── Portais (rects que detectam transição de cenário) ────────────────
porta4    = pygame.Rect(320, 448, 64, 16)   # cenário1→2 (porta de baixo)
porta2_4  = pygame.Rect(448, 0,   128, 16)  # cenário3→4
porta3_4  = pygame.Rect(448, 496, 128, 16)  # cenário6→centrocin
porta4_4  = pygame.Rect(576, 496, 128, 16)  # cenário6→loja

# ── Objetos decorativos por cenário ──────────────────────────────────
# Formato: lista de pygame.Rect (usados como colisão e para blit)
# O código legado usa variaveis.lista* como lista de IMAGENS e
# variaveis.listaobj* como lista de Rects.
# Aqui definimos apenas os Rects; as imagens virão de imagens.py.

def _banca(x, y): return pygame.Rect(x, y, 128, 48)
def _arvore(x, y): return pygame.Rect(x, y, 48, 48)
def _parede(x, y, w, h): return pygame.Rect(x, y, w, h)

# cenário 1 – área externa esquerda
_obj1 = [
    _parede(0, 0, 1024, 16), _parede(0, 496, 1024, 16),
    _parede(0, 0, 16, 512),  _parede(1008, 0, 16, 512),
    _arvore(96,  64),  _arvore(160, 64),
    _arvore(96,  192), _arvore(160, 192),
]

# cenário 2 – sala de aula
_obj2 = [
    _parede(0, 0, 1024, 16), _parede(0, 496, 1024, 16),
    _parede(0, 0, 16, 512),  _parede(1008, 0, 16, 512),
    _banca(128, 96), _banca(320, 96), _banca(512, 96), _banca(704, 96),
    _banca(128, 224), _banca(320, 224), _banca(512, 224), _banca(704, 224),
]

# cenário 3 – corredor
_obj3 = [
    _parede(0, 0, 1024, 16), _parede(0, 496, 1024, 16),
    _parede(0, 0, 16, 512),  _parede(1008, 0, 16, 512),
]

# cenário 4 – lab do Iyoda (posição inicial)
_obj4 = [
    _parede(0, 0, 1024, 16),   _parede(0, 496, 1024, 16),
    _parede(0, 0, 16, 512),    _parede(1008, 0, 16, 512),
    _banca(192, 128), _banca(448, 128), _banca(704, 128),
    _banca(192, 320), _banca(448, 320), _banca(704, 320),
    pygame.Rect(448, 400, 128, 48),   # mesa do professor
]

# cenário 5 – área com moitas
_obj5 = [
    _parede(0, 0, 1024, 16), _parede(0, 496, 1024, 16),
    _parede(0, 0, 16, 512),  _parede(1008, 0, 16, 512),
    _arvore(256, 128), _arvore(320, 128), _arvore(384, 128),
    _arvore(256, 256), _arvore(320, 256), _arvore(384, 256),
]

# cenário 6 – área central com entradas
_obj6 = [
    _parede(0, 0, 1024, 16), _parede(0, 496, 1024, 16),
    _parede(0, 0, 16, 512),  _parede(1008, 0, 16, 512),
    _banca(128, 128), _banca(704, 128),
]

# cenário 7 – centro de cura (centrocin)
_obj7 = [
    _parede(0, 0, 1024, 16), _parede(0, 496, 1024, 16),
    _parede(0, 0, 16, 512),  _parede(1008, 0, 16, 512),
    pygame.Rect(320, 128, 384, 64),   # balcão de cura
]

# cenário 8 – loja
_obj8 = [
    _parede(0, 0, 1024, 16), _parede(0, 496, 1024, 16),
    _parede(0, 0, 16, 512),  _parede(1008, 0, 16, 512),
    pygame.Rect(256, 96, 512, 64),    # balcão da loja
]

# cenário 9 – área com treinador boss
_obj9 = [
    _parede(0, 0, 1024, 16), _parede(0, 496, 1024, 16),
    _parede(0, 0, 16, 512),  _parede(1008, 0, 16, 512),
    _banca(384, 192),
]

# ── popula variaveis com os objetos ──────────────────────────────────
def inicializar():
    """
    Chamado após imagens.carregar().
    Preenche variaveis.listaobj* e variaveis.posobj*.
    """
    # Monta listaobj* (lista de Rects de colisão)
    variaveis.listaobj1 = _obj1
    variaveis.listaobj2 = _obj2
    variaveis.listaobj3 = _obj3
    variaveis.listaobj4 = _obj4
    variaveis.listaobj5 = _obj5
    variaveis.listaobj6 = _obj6
    variaveis.listaobj7 = _obj7
    variaveis.listaobj8 = _obj8
    variaveis.listaobj9 = _obj9

    # Monta lista* (lista de imagens decorativas) — placeholder: surface verde
    def _deco(qtd):
        s = pygame.Surface((32, 32), pygame.SRCALPHA)
        s.fill((60, 120, 60, 180))
        return [s] * qtd

    variaveis.lista1 = _deco(len(_obj1))
    variaveis.lista2 = _deco(len(_obj2))
    variaveis.lista3 = _deco(len(_obj3))
    variaveis.lista4 = _deco(len(_obj4))
    variaveis.lista5 = _deco(len(_obj5))
    variaveis.lista6 = _deco(len(_obj6))
    variaveis.lista7 = _deco(len(_obj7))
    variaveis.lista8 = _deco(len(_obj8))
    variaveis.lista9 = _deco(len(_obj9))

    # posobj* = tuplas (x,y) de cada objeto (centro do Rect)
    def _pos(lista): return tuple((r.x, r.y) for r in lista)
    variaveis.posobj1 = _pos(_obj1)
    variaveis.posobj2 = _pos(_obj2)
    variaveis.posobj3 = _pos(_obj3)
    variaveis.posobj4 = _pos(_obj4)
    variaveis.posobj5 = _pos(_obj5)
    variaveis.posobj6 = _pos(_obj6)
    variaveis.posobj7 = _pos(_obj7)
    variaveis.posobj8 = _pos(_obj8)
    variaveis.posobj9 = _pos(_obj9)

    variaveis.posobjatual   = variaveis.posobj4
    variaveis.listatual     = variaveis.lista4
    variaveis.listaobjatual = variaveis.listaobj4

    # gramas do cenário 1, 5 e 9
    import random
    def _gramas_gen(qtd, xmin, xmax, ymin, ymax):
        xs = tuple(random.randrange(xmin, xmax, 32) for _ in range(qtd))
        ys = tuple(random.randrange(ymin, ymax, 32) for _ in range(qtd))
        return (imagens.grama,)*qtd, xs, ys

    variaveis.gramas1,  variaveis.gramasx1,  variaveis.gramasy1  = _gramas_gen(8,  32, 800, 64, 400)
    variaveis.gramas5,  variaveis.gramasx5,  variaveis.gramasy5  = _gramas_gen(10, 200, 900, 100, 450)
    variaveis.gramas9,  variaveis.gramasx9,  variaveis.gramasy9  = _gramas_gen(6,  32, 900, 64, 400)