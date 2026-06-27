# ui/hud.py
# Responsável por toda renderização de texto e HUD usando pygame.font.
# Substitui o antigo sistema de "colagem de imagens de letras".

import pygame
from core.config import (
    BRANCO, PRETO, VERDE, VERMELHO, AMARELO, CINZA, CINZA_CL,
    AZUL_ESC, HUD_BARRA_W, HUD_BARRA_H, HUD_XP_W
)

_fontes: dict = {}


def inicializar():
    """Deve ser chamado uma única vez após pygame.init()."""
    _fontes['pequena'] = pygame.font.SysFont('monospace', 14, bold=True)
    _fontes['media']   = pygame.font.SysFont('monospace', 18, bold=True)
    _fontes['grande']  = pygame.font.SysFont('monospace', 22, bold=True)
    _fontes['dialogo'] = pygame.font.SysFont('monospace', 16, bold=False)


def _fonte(nome: str) -> pygame.font.Font:
    if not _fontes:
        inicializar()
    return _fontes[nome]


# ── Texto genérico ──────────────────────────────────────────────────────────

def texto(surface: pygame.Surface, msg: str, x: int, y: int,
          cor=BRANCO, tamanho='media'):
    surf = _fonte(tamanho).render(msg, True, cor)
    surface.blit(surf, (x, y))


# ── Caixa de diálogo ────────────────────────────────────────────────────────

def desenhar_caixa_dialogo(surface: pygame.Surface):
    """Fundo semi-transparente na faixa inferior."""
    rect = pygame.Rect(0, 384, 1024, 128)
    caixa = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    caixa.fill((20, 20, 40, 210))
    surface.blit(caixa, (rect.x, rect.y))
    pygame.draw.rect(surface, CINZA_CL, rect, 2)


def mostrar_dialogo(surface: pygame.Surface, msg: str, cor=BRANCO):
    """
    Exibe uma linha de texto na caixa de diálogo inferior.
    Não bloqueia – o chamador controla o tempo com clock/eventos.
    """
    desenhar_caixa_dialogo(surface)
    texto(surface, msg, 24, 420, cor, 'dialogo')


def mostrar_contador_item(surface: pygame.Surface, nome_item: str, qtd: int,
                          x: int = 800, y: int = 10):
    """
    Exibe 'Item x N' no canto superior direito (atualizado em tempo real).
    """
    msg = f'{nome_item}: {qtd}'
    # sombra
    surf_s = _fonte('media').render(msg, True, PRETO)
    surface.blit(surf_s, (x + 2, y + 2))
    surf = _fonte('media').render(msg, True, AMARELO)
    surface.blit(surf, (x, y))


# ── Barras de HP / XP ───────────────────────────────────────────────────────

def barra_hp(surface: pygame.Surface, hp: float, hp_max: float,
             x: int, y: int, largura: int = HUD_BARRA_W):
    ratio = max(0.0, hp / hp_max)
    cor = VERDE if ratio > 0.5 else AMARELO if ratio > 0.25 else VERMELHO
    # fundo
    pygame.draw.rect(surface, CINZA, (x, y, largura, HUD_BARRA_H))
    # preenchimento
    pygame.draw.rect(surface, cor, (x, y, int(largura * ratio), HUD_BARRA_H))
    pygame.draw.rect(surface, CINZA_CL, (x, y, largura, HUD_BARRA_H), 1)


def barra_xp(surface: pygame.Surface, xp: float, xp_max: float,
             x: int, y: int, largura: int = HUD_XP_W):
    ratio = max(0.0, min(1.0, xp / xp_max)) if xp_max > 0 else 0
    pygame.draw.rect(surface, CINZA, (x, y, largura, HUD_BARRA_H))
    pygame.draw.rect(surface, (80, 160, 255), (x, y, int(largura * ratio), HUD_BARRA_H))
    pygame.draw.rect(surface, CINZA_CL, (x, y, largura, HUD_BARRA_H), 1)


# ── Info dos CinMons em batalha ──────────────────────────────────────────────

def info_cinmon_aliado(surface: pygame.Surface, cinmon, px: int, py: int):
    """Bloco de informações do CinMon do jogador (canto inferior esquerdo da HUD)."""
    texto(surface, cinmon.nome.upper(), px, py - 24, BRANCO, 'media')
    texto(surface, f'Nv {cinmon.nivel}', px + 180, py - 24, AMARELO, 'pequena')
    barra_hp(surface, cinmon.hp, cinmon.hp_max, px, py)
    texto(surface, f'HP {int(cinmon.hp)}/{cinmon.hp_max}', px, py + 14, CINZA_CL, 'pequena')
    barra_xp(surface, cinmon.xp, cinmon.nivel * 10, px, py + 30)


def info_cinmon_inimigo(surface: pygame.Surface, cinmon, px: int, py: int):
    """Bloco de informações do CinMon inimigo (canto superior direito da HUD)."""
    texto(surface, cinmon.nome.upper(), px, py - 24, BRANCO, 'media')
    texto(surface, f'Nv {cinmon.nivel}', px + 180, py - 24, AMARELO, 'pequena')
    barra_hp(surface, cinmon.hp, cinmon.hp_max, px, py)
    texto(surface, f'HP {int(cinmon.hp)}/{cinmon.hp_max}', px, py + 14, CINZA_CL, 'pequena')


# ── Menu de batalha ──────────────────────────────────────────────────────────

OPCOES_MENU = ['LUTAR', 'TROCAR', 'BOLSA', 'FUGIR']

def menu_batalha(surface: pygame.Surface, cursor_x: int, cursor_y: int):
    """
    Desenha o menu 2×2 na faixa de diálogo.
    cursor_x  in {0,1}, cursor_y in {0,1}
    """
    desenhar_caixa_dialogo(surface)
    posicoes = [
        (520, 395), (750, 395),
        (520, 445), (750, 445),
    ]
    for i, (ox, oy) in enumerate(posicoes):
        cx, cy = i % 2, i // 2
        selecionado = (cx == cursor_x and cy == cursor_y)
        cor = AMARELO if selecionado else BRANCO
        prefix = '► ' if selecionado else '  '
        texto(surface, prefix + OPCOES_MENU[i], ox, oy, cor, 'media')


def menu_ataques(surface: pygame.Surface, ataques: dict, cursor: int):
    """
    Exibe os ataques disponíveis (até 4) na faixa de diálogo.
    cursor in {0,1,2,3}
    """
    desenhar_caixa_dialogo(surface)
    posicoes = [(32, 395), (280, 395), (32, 445), (280, 445)]
    for i, (chave, atk) in enumerate(list(ataques.items())[:4]):
        ox, oy = posicoes[i]
        selecionado = (i == cursor)
        cor = AMARELO if selecionado else BRANCO
        prefix = '► ' if selecionado else '  '
        texto(surface, prefix + atk.nome.upper(), ox, oy, cor, 'media')
        texto(surface, f'PP {atk.pp}/{atk.pp_max}', ox + 2, oy + 18, CINZA_CL, 'pequena')


# ── Notificação flutuante (efeito de coleta) ─────────────────────────────────

class NotificacaoFlutuante:
    """
    Texto que sobe e some, usado ao coletar itens.
    Não bloqueia o loop principal.
    """
    def __init__(self, msg: str, x: int, y: int, cor=AMARELO, duracao: int = 90):
        self.msg = msg
        self.x = float(x)
        self.y = float(y)
        self.cor = cor
        self.duracao = duracao
        self.tick = 0
        self.ativa = True

    def atualizar(self):
        self.tick += 1
        self.y -= 0.8
        if self.tick >= self.duracao:
            self.ativa = False

    def desenhar(self, surface: pygame.Surface):
        if not self.ativa:
            return
        alpha = max(0, 255 - int(255 * self.tick / self.duracao))
        surf = _fonte('media').render(self.msg, True, self.cor)
        surf.set_alpha(alpha)
        surface.blit(surf, (int(self.x), int(self.y)))