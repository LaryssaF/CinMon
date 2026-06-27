# ui/hud.py
import pygame
from core.config import (BRANCO, PRETO, VERDE, VERMELHO, AMARELO,
                          CINZA, CINZA_CL, AZUL_ESC,
                          HUD_BARRA_W, HUD_BARRA_H, HUD_XP_W)

# Fontes (inicializadas em inicializar_hud)
_fonte_sm: pygame.font.Font | None = None
_fonte_md: pygame.font.Font | None = None
_fonte_lg: pygame.font.Font | None = None


def inicializar_hud() -> None:
    """Deve ser chamado uma única vez após pygame.init()."""
    global _fonte_sm, _fonte_md, _fonte_lg
    _fonte_sm = pygame.font.SysFont("monospace", 14)
    _fonte_md = pygame.font.SysFont("monospace", 18, bold=True)
    _fonte_lg = pygame.font.SysFont("monospace", 26, bold=True)


# ------------------------------------------------------------------
def texto(surface: pygame.Surface, msg: str, x: int, y: int,
          cor=BRANCO, fonte: str = "md") -> None:
    """Imprime `msg` na posição (x, y)."""
    f = {"sm": _fonte_sm, "md": _fonte_md, "lg": _fonte_lg}.get(fonte, _fonte_md)
    surf = f.render(msg, True, cor)
    surface.blit(surf, (x, y))


# ------------------------------------------------------------------
def barra(surface: pygame.Surface, x: int, y: int,
          valor: float, maximo: float,
          cor_preench=VERDE,
          w: int = HUD_BARRA_W, h: int = HUD_BARRA_H) -> None:
    """Desenha uma barra de progresso (HP, XP, etc.)."""
    pygame.draw.rect(surface, CINZA, (x, y, w, h))
    if maximo > 0:
        fill_w = int(w * max(0, min(valor, maximo)) / maximo)
        pygame.draw.rect(surface, cor_preench, (x, y, fill_w, h))
    pygame.draw.rect(surface, CINZA_CL, (x, y, w, h), 1)


# ------------------------------------------------------------------
def hud_jogador(surface: pygame.Surface,
                hp: int, hp_max: int,
                xp: int, xp_max: int,
                nivel: int = 1) -> None:
    """Painel fixo no canto superior esquerdo."""
    # Fundo semitransparente
    painel = pygame.Surface((300, 60), pygame.SRCALPHA)
    painel.fill((0, 0, 0, 140))
    surface.blit(painel, (8, 8))

    texto(surface, f"Nv {nivel}  HP", 14, 12, BRANCO, "sm")
    barra(surface, 14, 28, hp, hp_max, VERMELHO)
    texto(surface, f"{hp}/{hp_max}", 170, 26, CINZA_CL, "sm")

    texto(surface, "XP", 14, 44, BRANCO, "sm")
    barra(surface, 14, 54, xp, xp_max, AMARELO, w=HUD_XP_W)


# ------------------------------------------------------------------
def mostrar_contador_item(surface: pygame.Surface,
                           nome: str, qtd: int,
                           x: int = 10, y: int = 80) -> None:
    texto(surface, f"{nome}: {qtd}", x, y, AMARELO, "sm")


# ------------------------------------------------------------------
# Sistema de notificações (mensagem flutuante)
_notificacoes: list[dict] = []


def notificar(msg: str, duracao: int = 180) -> None:
    """Adiciona uma notificação flutuante (duracao em frames)."""
    _notificacoes.append({"msg": msg, "ttl": duracao})


def desenhar_notificacoes(surface: pygame.Surface) -> None:
    """Atualiza e desenha todas as notificações ativas."""
    mortas = []
    for i, n in enumerate(_notificacoes):
        alpha = min(255, n["ttl"] * 4)
        s = pygame.Surface((300, 28), pygame.SRCALPHA)
        s.fill((0, 0, 0, int(alpha * 0.6)))
        surface.blit(s, (8, 100 + i * 32))
        cor = (*VERDE, alpha)
        f = _fonte_sm
        surf = f.render(n["msg"], True, VERDE)
        surf.set_alpha(alpha)
        surface.blit(surf, (14, 104 + i * 32))
        n["ttl"] -= 1
        if n["ttl"] <= 0:
            mortas.append(i)
    for i in reversed(mortas):
        _notificacoes.pop(i)