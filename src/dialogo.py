# ui/dialogo.py
"""
Gerenciador de diálogo não-bloqueante.
- Exibe texto caractere a caractere (typewriter).
- O jogador avança com Espaço.
- Nunca usa time.sleep().
"""
import pygame
from core.config import BRANCO, PRETO, CINZA_CL, LARGURA, ALTURA


class GerenciadorDialogo:
    def __init__(self):
        self._fila: list[str] = []
        self._atual: str = ""
        self._visivel: str = ""
        self._timer: int = 0
        self._velocidade: int = 2   # frames por caractere
        self.ativo: bool = False

        self._fonte = pygame.font.SysFont("monospace", 16)

    # ------------------------------------------------------------------
    def falar(self, msg: str) -> None:
        self._fila.append(msg)
        if not self.ativo:
            self._proximo()

    def falar_varias(self, msgs: list[str]) -> None:
        for m in msgs:
            self.falar(m)

    # ------------------------------------------------------------------
    def _proximo(self) -> None:
        if self._fila:
            self._atual = self._fila.pop(0)
            self._visivel = ""
            self._timer = 0
            self.ativo = True
        else:
            self.ativo = False

    # ------------------------------------------------------------------
    def atualizar(self) -> None:
        if not self.ativo:
            return
        self._timer += 1
        if self._timer >= self._velocidade:
            self._timer = 0
            if len(self._visivel) < len(self._atual):
                self._visivel += self._atual[len(self._visivel)]

    def avancar(self) -> None:
        """Chamado quando o jogador pressiona Espaço."""
        if not self.ativo:
            return
        if len(self._visivel) < len(self._atual):
            # Completa o texto de uma vez
            self._visivel = self._atual
        else:
            self._proximo()

    # ------------------------------------------------------------------
    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativo:
            return

        # Caixa de diálogo
        box_h = 110
        box_y = ALTURA - box_h - 8
        box = pygame.Surface((LARGURA - 16, box_h), pygame.SRCALPHA)
        box.fill((0, 0, 0, 200))
        surface.blit(box, (8, box_y))
        pygame.draw.rect(surface, CINZA_CL, (8, box_y, LARGURA - 16, box_h), 2)

        # Quebra de linha simples
        palavras = self._visivel.split(" ")
        linhas, linha_atual = [], ""
        for p in palavras:
            teste = linha_atual + p + " "
            if self._fonte.size(teste)[0] > LARGURA - 48:
                linhas.append(linha_atual)
                linha_atual = p + " "
            else:
                linha_atual = teste
        linhas.append(linha_atual)

        for i, l in enumerate(linhas[:4]):
            surf = self._fonte.render(l, True, BRANCO)
            surface.blit(surf, (20, box_y + 10 + i * 22))

        # Indicador de "pressione Espaço"
        if len(self._visivel) >= len(self._atual):
            ind = self._fonte.render("[ Espaço ]", True, CINZA_CL)
            surface.blit(ind, (LARGURA - 120, box_y + box_h - 22))