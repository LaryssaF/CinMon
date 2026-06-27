# scenes/gerenciador.py
"""
Padrão State: cada cena é um objeto com update() e draw().
GerenciadorCenas mantém a cena ativa e faz a transição entre elas.
"""
import pygame


class Cena:
    """Interface base de uma cena."""

    def __init__(self, gerenciador: "GerenciadorCenas"):
        self.gerenciador = gerenciador

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self) -> None:
        pass

    def draw(self, surface: pygame.Surface) -> None:
        pass


# ------------------------------------------------------------------
class GerenciadorCenas:
    def __init__(self):
        self._cena_atual: Cena | None = None

    def trocar(self, cena: Cena) -> None:
        self._cena_atual = cena

    def handle_event(self, event: pygame.event.Event) -> None:
        if self._cena_atual:
            self._cena_atual.handle_event(event)

    def update(self) -> None:
        if self._cena_atual:
            self._cena_atual.update()

    def draw(self, surface: pygame.Surface) -> None:
        if self._cena_atual:
            self._cena_atual.draw(surface)