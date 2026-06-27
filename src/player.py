# entities/player.py
# Classe Player isolada, sem dependências globais de variaveis.py.

import pygame
from core.config import PLAYER_W, PLAYER_H, LARGURA, ALTURA, VEL


class Player:
    """
    Gerencia posição, movimento e colisão do personagem do jogador.

    Parâmetros
    ----------
    x, y        : posição inicial em pixels
    imagens     : dict com chaves 'frente','atras','direita','esquerda',
                  'andando_frente1','andando_frente2', etc.
    """

    DIRECOES = ('direita', 'esquerda', 'cima', 'baixo')

    def __init__(self, x: int, y: int, imagens: dict):
        self.x = float(x)
        self.y = float(y)
        self.vel = VEL
        self.w = PLAYER_W
        self.h = PLAYER_H
        self.imagens = imagens
        self.visual_atual = imagens.get('frente')
        self._andada = 0           # alterna sprites de caminhada

        # rect usado para colisão
        self.rect = pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    # ── Movimento ────────────────────────────────────────────────────────────

    def mover(self, direcao: str, objetos_colisao: list[pygame.Rect]) -> bool:
        """
        Tenta mover o player na direção dada.
        Retorna True se o movimento foi realizado, False se bloqueado.
        """
        dx = dy = 0
        if direcao == 'direita':
            dx = self.vel
            self._atualizar_visual('direita')
        elif direcao == 'esquerda':
            dx = -self.vel
            self._atualizar_visual('esquerda')
        elif direcao == 'cima':
            dy = -self.vel
            self._atualizar_visual('cima')
        elif direcao == 'baixo':
            dy = self.vel
            self._atualizar_visual('baixo')

        nx = self.x + dx
        ny = self.y + dy

        if self._fora_dos_limites(nx, ny):
            return False

        nr = pygame.Rect(int(nx), int(ny), self.w, self.h)
        for obj in objetos_colisao:
            if nr.colliderect(obj):
                return False

        self.x, self.y = nx, ny
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)
        self._andada = 1 - self._andada   # alterna animação
        return True

    def set_posicao(self, x: int, y: int):
        self.x, self.y = float(x), float(y)
        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    # ── Verificação de frente (para interação) ───────────────────────────────

    def rect_frente(self) -> pygame.Rect:
        """
        Retorna um rect de 64×64 imediatamente à frente do player,
        útil para detectar interações (falar com NPC, coletar item).
        """
        r = self.rect.copy()
        if self.visual_atual in (
            self.imagens.get('frente'),
            self.imagens.get('andando_frente1'),
            self.imagens.get('andando_frente2'),
        ):
            r.y += self.h
        elif self.visual_atual in (
            self.imagens.get('atras'),
            self.imagens.get('andando_atras1'),
            self.imagens.get('andando_atras2'),
        ):
            r.y -= self.h
        elif self.visual_atual in (
            self.imagens.get('direita'),
            self.imagens.get('andando_direita1'),
            self.imagens.get('andando_direita2'),
        ):
            r.x += self.w
        elif self.visual_atual in (
            self.imagens.get('esquerda'),
            self.imagens.get('andando_esquerda1'),
            self.imagens.get('andando_esquerda2'),
        ):
            r.x -= self.w
        return r

    # ── Renderização ─────────────────────────────────────────────────────────

    def desenhar(self, surface: pygame.Surface):
        if self.visual_atual:
            surface.blit(self.visual_atual, (int(self.x), int(self.y)))

    # ── Interno ──────────────────────────────────────────────────────────────

    def _atualizar_visual(self, direcao: str):
        suf = '1' if self._andada == 0 else '2'
        mapa = {
            'direita':   f'andando_direita{suf}',
            'esquerda':  f'andando_esquerda{suf}',
            'cima':      f'andando_atras{suf}',
            'baixo':     f'andando_frente{suf}',
        }
        chave = mapa.get(direcao)
        parado = {'direita': 'direita', 'esquerda': 'esquerda',
                  'cima': 'atras', 'baixo': 'frente'}
        self.visual_atual = (
            self.imagens.get(chave) or self.imagens.get(parado[direcao])
        )

    def _fora_dos_limites(self, x: float, y: float) -> bool:
        return x < 0 or x + self.w > LARGURA or y < 0 or y + self.h > ALTURA