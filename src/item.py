# entities/item.py
import pygame
from core.config import VERDE, AMARELO


class ItemMapa:
    """Um item visível no mapa que pode ser coletado pelo jogador."""

    def __init__(self, nome: str, x: int, y: int, w: int = 24, h: int = 24):
        self.nome = nome
        self.rect = pygame.Rect(x, y, w, h)
        self.coletado = False

        self.surface = pygame.Surface((w, h), pygame.SRCALPHA)
        self.surface.fill(AMARELO)
        pygame.draw.rect(self.surface, (180, 140, 0), (0, 0, w, h), 2)

        try:
            img = pygame.image.load(
                f"assets/sprites/item_{nome.lower()}.png"
            ).convert_alpha()
            self.surface = pygame.transform.scale(img, (w, h))
        except Exception:
            pass

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.coletado:
            surface.blit(self.surface, self.rect)


# ------------------------------------------------------------------
class Inventario:
    """Dicionário simples nome→quantidade."""

    def __init__(self):
        self._itens: dict[str, int] = {}

    def adicionar(self, nome: str, qtd: int = 1) -> None:
        self._itens[nome] = self._itens.get(nome, 0) + qtd

    def quantidade(self, nome: str) -> int:
        return self._itens.get(nome, 0)

    def itens(self) -> dict:
        return dict(self._itens)


# ------------------------------------------------------------------
def verificar_coleta(
    player_rect: pygame.Rect,
    itens: list[ItemMapa],
    inventario: Inventario,
) -> str | None:
    """Verifica se o player está sobre algum item e o coleta. Retorna o nome ou None."""
    for item in itens:
        if not item.coletado and player_rect.colliderect(item.rect.inflate(8, 8)):
            item.coletado = True
            inventario.adicionar(item.nome)
            return item.nome
    return None