# entities/item.py
# Sistema de itens coletáveis no mapa.
# O jogador interage (Espaço) e o item some, adicionando ao inventário.

import pygame
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ItemMapa:
    """
    Representa um item visível no chão do cenário.

    Atributos
    ---------
    nome    : identificador do item (ex: 'crachabola', 'potion')
    imagem  : Surface do sprite do item
    x, y    : posição no mapa
    coletado: se já foi coletado (some do mapa)
    """
    nome: str
    imagem: pygame.Surface
    x: int
    y: int
    coletado: bool = False

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(self.x, self.y, self.imagem.get_width(),
                           self.imagem.get_height())

    def desenhar(self, surface: pygame.Surface):
        if not self.coletado:
            surface.blit(self.imagem, (self.x, self.y))


class Inventario:
    """
    Inventário do jogador: mapeia nome_do_item → quantidade.
    Não depende de nenhum módulo legado.
    """

    def __init__(self):
        self._itens: dict[str, int] = {}

    def adicionar(self, nome: str, qtd: int = 1):
        self._itens[nome] = self._itens.get(nome, 0) + qtd

    def remover(self, nome: str, qtd: int = 1) -> bool:
        """Remove qtd unidades. Retorna False se não houver quantidade."""
        atual = self._itens.get(nome, 0)
        if atual < qtd:
            return False
        self._itens[nome] = atual - qtd
        return True

    def quantidade(self, nome: str) -> int:
        return self._itens.get(nome, 0)

    def itens(self) -> dict[str, int]:
        return dict(self._itens)

    def para_lista(self) -> list[tuple[str, int]]:
        """Serialização simples para save."""
        return list(self._itens.items())

    @classmethod
    def de_lista(cls, dados: list[tuple[str, int]]) -> 'Inventario':
        inv = cls()
        for nome, qtd in dados:
            inv._itens[nome] = qtd
        return inv


def verificar_coleta(player_rect_frente: pygame.Rect,
                     itens_mapa: list[ItemMapa],
                     inventario: Inventario) -> Optional[str]:
    """
    Verifica se o player está de frente para algum item e,
    se sim, coleta e retorna o nome do item.
    Retorna None se nenhum item foi coletado.
    """
    for item in itens_mapa:
        if not item.coletado and player_rect_frente.colliderect(item.rect):
            item.coletado = True
            inventario.adicionar(item.nome)
            return item.nome
    return None