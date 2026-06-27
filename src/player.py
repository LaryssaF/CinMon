# entities/player.py
import pygame
from core.config import (LARGURA, ALTURA, PLAYER_W, PLAYER_H,
                          VEL, POS_INICIAL, AZUL_ESC)


class Player:
    """Personagem controlado pelo jogador."""

    def __init__(self):
        self.x, self.y = POS_INICIAL
        self.w = PLAYER_W
        self.h = PLAYER_H
        self.vel = VEL

        # Sprite placeholder (retângulo colorido) – substituir por imagem real
        self.surface = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        self.surface.fill(AZUL_ESC)
        # Olhos
        pygame.draw.circle(self.surface, (255, 255, 255), (20, 22), 7)
        pygame.draw.circle(self.surface, (255, 255, 255), (44, 22), 7)
        pygame.draw.circle(self.surface, (0, 0, 0),       (22, 23), 3)
        pygame.draw.circle(self.surface, (0, 0, 0),       (46, 23), 3)

        # Tentativa de carregar sprite real
        try:
            img = pygame.image.load("assets/sprites/player.png").convert_alpha()
            self.surface = pygame.transform.scale(img, (self.w, self.h))
        except Exception:
            pass  # mantém placeholder

        self.rect = pygame.Rect(self.x, self.y, self.w, self.h)

    # ------------------------------------------------------------------
    def mover(self, direcao: str, objetos_colisao: list[pygame.Rect]) -> None:
        """Move o player em 'direcao' se não colidir com nada."""
        dx, dy = 0, 0
        if direcao == "esquerda":
            dx = -self.vel
        elif direcao == "direita":
            dx = self.vel
        elif direcao == "cima":
            dy = -self.vel
        elif direcao == "baixo":
            dy = self.vel

        novo = self.rect.move(dx, dy)

        # Limites da tela
        novo.clamp_ip(pygame.Rect(0, 0, LARGURA, ALTURA))

        # Colisão com objetos
        for obj in objetos_colisao:
            if novo.colliderect(obj):
                return  # bloqueia movimento

        self.rect = novo
        self.x, self.y = self.rect.topleft

    # ------------------------------------------------------------------
    def desenhar(self, surface: pygame.Surface) -> None:
        surface.blit(self.surface, self.rect)