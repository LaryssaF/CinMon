# ui/dialogo.py
# Gerencia a exibição de mensagens de forma NÃO-BLOQUEANTE.
# Elimina o uso de time.sleep() para mostrar texto, que travava o jogo.

import pygame
from ui.hud import desenhar_caixa_dialogo, texto
from core.config import BRANCO, AMARELO, CINZA_CL

VELOCIDADE_TEXTO = 2   # frames entre cada caractere


class GerenciadorDialogo:
    """
    Fila de mensagens exibidas com efeito de 'digitação' (typewriter).
    
    Uso:
        dialogo = GerenciadorDialogo()
        dialogo.falar("Olá, seja bem-vindo!")
        dialogo.falar("Escolha seu CinMon.")

        # dentro do loop:
        dialogo.atualizar()
        dialogo.desenhar(janela)

        if tecla[K_SPACE] and dialogo.esperando_input:
            dialogo.avancar()
    """

    def __init__(self):
        self._fila: list[str] = []
        self._texto_atual: str = ''
        self._chars_visiveis: int = 0
        self._timer: int = 0
        self._concluido: bool = True   # True quando sem mensagens na fila
        self.esperando_input: bool = False

    # ── API pública ──────────────────────────────────────────────────────────

    @property
    def ativo(self) -> bool:
        return not self._concluido or bool(self._fila)

    def falar(self, msg: str):
        """Enfileira uma mensagem."""
        self._fila.append(msg)
        if self._concluido:
            self._proximo()

    def falar_varias(self, msgs: list[str]):
        for m in msgs:
            self.falar(m)

    def avancar(self):
        """Chamado quando o jogador pressiona Espaço."""
        if not self.esperando_input:
            # acelera: mostra o texto todo de uma vez
            self._chars_visiveis = len(self._texto_atual)
        else:
            self.esperando_input = False
            self._proximo()

    def limpar(self):
        self._fila.clear()
        self._texto_atual = ''
        self._chars_visiveis = 0
        self._concluido = True
        self.esperando_input = False

    # ── Loop ─────────────────────────────────────────────────────────────────

    def atualizar(self):
        if self._concluido:
            return
        if self._chars_visiveis < len(self._texto_atual):
            self._timer += 1
            if self._timer >= VELOCIDADE_TEXTO:
                self._timer = 0
                self._chars_visiveis += 1
        else:
            # texto completo – aguarda input do jogador
            if not self.esperando_input:
                self.esperando_input = True

    def desenhar(self, surface: pygame.Surface):
        if self._concluido and not self._fila:
            return
        desenhar_caixa_dialogo(surface)
        # texto visível até agora
        visivel = self._texto_atual[:self._chars_visiveis]
        texto(surface, visivel, 24, 420, BRANCO, 'dialogo')
        # indicador "pressione espaço"
        if self.esperando_input:
            texto(surface, '▼', 980, 490, AMARELO, 'pequena')

    # ── Interno ──────────────────────────────────────────────────────────────

    def _proximo(self):
        if self._fila:
            self._texto_atual = self._fila.pop(0)
            self._chars_visiveis = 0
            self._timer = 0
            self._concluido = False
            self.esperando_input = False
        else:
            self._concluido = True
            self.esperando_input = False