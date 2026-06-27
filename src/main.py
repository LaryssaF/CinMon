# main.py  –  CinMon
# Loop principal limpo (~120 linhas), conforme arquitetura de migracao.md
import sys
import pygame

from core.config import LARGURA, ALTURA, FPS, PRETO
from ui import hud
from scenes.gerenciador import GerenciadorCenas
from scenes.exploracao import CenaExploracao


def main() -> None:
    pygame.init()
    pygame.mixer.init()
    pygame.display.set_caption("CinMon — Centro de Informática")

    screen = pygame.display.set_mode((LARGURA, ALTURA))
    clock  = pygame.time.Clock()

    # HUD precisa ser inicializado APÓS pygame.init()
    hud.inicializar_hud()

    # Gerenciador de cenas
    gerenciador = GerenciadorCenas()
    gerenciador.trocar(CenaExploracao(gerenciador))

    # ----------------------------------------------------------------
    # Loop principal
    # ----------------------------------------------------------------
    rodando = True
    while rodando:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                rodando = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    rodando = False
            gerenciador.handle_event(event)

        gerenciador.update()

        screen.fill(PRETO)
        gerenciador.draw(screen)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()