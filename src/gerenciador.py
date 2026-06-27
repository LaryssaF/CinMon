# scenes/gerenciador.py
# Padrão de projeto: State (Máquina de estados para as cenas do jogo).
# Cada cena é uma classe com métodos: processar_eventos, atualizar, desenhar.

import pygame
import sys


class Cena:
    """Interface base para todas as cenas."""

    def processar_eventos(self, eventos: list[pygame.event.Event]):
        pass

    def atualizar(self, dt: float):
        pass

    def desenhar(self, surface: pygame.Surface):
        pass

    def proxima_cena(self) -> 'Cena | None':
        """Retorna a próxima cena quando a atual terminar, ou None."""
        return None


class GerenciadorCenas:
    """
    Controla qual cena está ativa e delega os três métodos do loop.
    
    Uso:
        gerenciador = GerenciadorCenas(cena_inicial)
        while rodando:
            eventos = pygame.event.get()
            gerenciador.processar_eventos(eventos)
            gerenciador.atualizar(dt)
            gerenciador.desenhar(janela)
            proxima = gerenciador.cena_atual.proxima_cena()
            if proxima:
                gerenciador.trocar(proxima)
    """

    def __init__(self, cena_inicial: Cena):
        self._cena: Cena = cena_inicial

    @property
    def cena_atual(self) -> Cena:
        return self._cena

    def trocar(self, nova_cena: Cena):
        self._cena = nova_cena

    def processar_eventos(self, eventos):
        self._cena.processar_eventos(eventos)

    def atualizar(self, dt: float):
        self._cena.atualizar(dt)

    def desenhar(self, surface: pygame.Surface):
        self._cena.desenhar(surface)