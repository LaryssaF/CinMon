# imagens.py
"""
Stub de carregamento de assets.
Tenta carregar os arquivos reais de assets/.
Se não encontrar, gera superfícies placeholder coloridas para que o
jogo inicialize e rode sem travar com FileNotFoundError.
"""
import os
import pygame

# ── dimensões padrão dos sprites de cinmon ──────────────────────────
largural = 80
altural  = 80

# ── superfícies placeholder ──────────────────────────────────────────
def _surf(w, h, cor, texto=""):
    s = pygame.Surface((w, h), pygame.SRCALPHA)
    s.fill(cor)
    if texto:
        try:
            f = pygame.font.SysFont("monospace", 11)
            s.blit(f.render(texto, True, (255,255,255)), (2, 2))
        except Exception:
            pass
    return s

def _load(path, w=None, h=None, fallback_cor=(80,80,80), fallback_texto=""):
    """Carrega imagem do disco; devolve placeholder se não existir."""
    try:
        img = pygame.image.load(path).convert_alpha()
        if w and h:
            img = pygame.transform.scale(img, (w, h))
        return img
    except Exception:
        fw = w or largural
        fh = h or altural
        return _surf(fw, fh, fallback_cor, fallback_texto)

def _load_sound(path):
    try:
        return pygame.mixer.Sound(path)
    except Exception:
        class _FakeSound:
            def play(self, *a, **k): pass
            def stop(self, *a, **k): pass
        return _FakeSound()

# ── variáveis globais do módulo (preenchidas em carregar()) ──────────
player      = None
frente      = None
atras       = None
lado        = None

cenario1    = None
cenario2    = None
cenario3    = None
cenario4    = None
cenario5    = None
cenario6    = None
cenario9    = None
centrocin   = None
fundo       = None
fundo_menu  = None

balaofala   = None
molde       = None
molde2      = None
molde3      = None
barra       = None
auxhp       = None
auxxp       = None
setinha     = None
botoes_menu = None
crachabola  = None
potion      = None
grama       = None

som_clique  = None
musica_principal = None
musica_batalha   = None

W, H = 1024, 512   # dimensões da janela

def carregar():
    """Chamada após pygame.init() e display.set_mode()."""
    global player, frente, atras, lado
    global cenario1, cenario2, cenario3, cenario4, cenario5, cenario6, cenario9
    global centrocin, fundo, fundo_menu
    global balaofala, molde, molde2, molde3, barra, auxhp, auxxp
    global setinha, botoes_menu, crachabola, potion, grama
    global som_clique, largural, altural

    A = "assets"  # raiz dos assets

    # ── sprites do jogador ──
    player = _load(f"{A}/sprites/player.png",  64, 64, (20,40,100), "player")
    frente = _load(f"{A}/sprites/frente.png",  64, 64, (20,40,100), "frente")
    atras  = _load(f"{A}/sprites/atras.png",   64, 64, (20,40,100), "atras")
    lado   = _load(f"{A}/sprites/lado.png",    64, 64, (20,40,100), "lado")

    # ── cenários ──
    def _cenario(n, cor):
        return _load(f"{A}/cenarios/cenario{n}.png", W, H, cor, f"cenário {n}")

    cenario1  = _cenario(1, (34, 80, 34))
    cenario2  = _cenario(2, (34, 60, 80))
    cenario3  = _cenario(3, (80, 60, 34))
    cenario4  = _cenario(4, (60, 34, 80))
    cenario5  = _cenario(5, (80, 34, 60))
    cenario6  = _cenario(6, (34, 80, 80))
    cenario9  = _cenario(9, (80, 80, 34))
    centrocin = _load(f"{A}/cenarios/centrocin.png", W, H, (60,60,90), "centrocin")
    fundo     = _load(f"{A}/cenarios/fundo.png",     W, H, (20,20,40), "fundo batalha")
    fundo_menu = _load(f"{A}/cenarios/fundo_menu.png", W, H, (10,10,30), "menu")

    # ── HUD / UI ──
    balaofala  = _load(f"{A}/ui/balaofala.png",  896, 128, (30,30,30), "balão")
    molde      = _load(f"{A}/ui/molde.png",       W,  128, (40,40,40), "molde")
    molde2     = _load(f"{A}/ui/molde2.png",      W,  128, (50,40,40), "molde2")
    molde3     = _load(f"{A}/ui/molde3.png",      W,  128, (40,50,40), "molde3")
    barra      = _load(f"{A}/ui/barra.png",       200,  20, (60,60,60), "barra")
    auxhp      = _load(f"{A}/ui/auxhp.png",       150,  10, (200,40,40), "HP")
    auxxp      = _load(f"{A}/ui/auxxp.png",       270,  10, (255,220,0), "XP")
    setinha    = _load(f"{A}/ui/setinha.png",      16,  16, (255,255,255), "►")
    botoes_menu = _load(f"{A}/ui/botoes_menu.png", 300, 100, (50,50,80), "botões")
    crachabola = _load(f"{A}/itens/crachabola.png", 32,  32, (255,0,0), "bola")
    potion     = _load(f"{A}/itens/potion.png",     32,  32, (0,200,200), "poção")
    grama      = _load(f"{A}/mapa/grama.png",       32,  32, (0,160,0), "grama")

    # ── sons ──
    som_clique = _load_sound(f"{A}/sons/clique.wav")

    # carrega músicas (apenas os caminhos; pygame.mixer.music não retorna objeto)
    # usamos variáveis para os caminhos
    global musica_principal, musica_batalha
    musica_principal = f"{A}/sons/musica_principal.ogg"
    musica_batalha   = f"{A}/sons/musica_batalha.ogg"