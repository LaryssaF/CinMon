# scenes/exploracao.py
import pygame
from scenes.gerenciador import Cena, GerenciadorCenas
from entities.player import Player
from entities.item import ItemMapa, Inventario, verificar_coleta
from ui import hud, dialogo as dlg_mod
from core.config import (LARGURA, ALTURA, VERDE, CINZA, PRETO,
                          AZUL_ESC, BRANCO, AMARELO)


class CenaExploracao(Cena):
    def __init__(self, gerenciador: GerenciadorCenas):
        super().__init__(gerenciador)

        self.player = Player()
        self.inventario = Inventario()
        self.dialogo = dlg_mod.GerenciadorDialogo()

        # Objetos de colisão (paredes, bancadas, etc.)
        self.colisoes: list[pygame.Rect] = [
            pygame.Rect(0,   0,   LARGURA, 16),   # borda superior
            pygame.Rect(0,   ALTURA - 16, LARGURA, 16),  # borda inferior
            pygame.Rect(0,   0,   16, ALTURA),    # borda esquerda
            pygame.Rect(LARGURA - 16, 0, 16, ALTURA),    # borda direita
            pygame.Rect(200, 150, 180, 32),        # bancada de exemplo
            pygame.Rect(600, 300, 200, 32),        # bancada de exemplo 2
        ]

        # Itens espalhados pelo mapa
        self.itens: list[ItemMapa] = [
            ItemMapa("Pokebola", 300, 200),
            ItemMapa("Poção",    550, 120),
            ItemMapa("Pokebola", 700, 350),
        ]

        # Estado de salvamento
        self._hp     = 80
        self._hp_max = 100
        self._xp     = 40
        self._xp_max = 100
        self._nivel  = 1

        # Diálogo de boas-vindas
        self.dialogo.falar_varias([
            "Bem-vindo ao CIn!  Use as setas para mover.",
            "Pressione Espaço para coletar itens e avançar diálogos.",
            "Pressione S para salvar seu progresso.",
        ])

        # Fundo do mapa (placeholder com grid)
        self._fundo = self._gerar_fundo()

    # ------------------------------------------------------------------
    def _gerar_fundo(self) -> pygame.Surface:
        s = pygame.Surface((LARGURA, ALTURA))
        s.fill((34, 60, 34))      # grama escura
        for cx in range(0, LARGURA, 64):
            for cy in range(0, ALTURA, 64):
                cor = (38, 66, 38) if (cx // 64 + cy // 64) % 2 == 0 else (30, 54, 30)
                pygame.draw.rect(s, cor, (cx, cy, 64, 64))
        # Bancadas
        for r in self.colisoes[4:]:
            pygame.draw.rect(s, (90, 60, 30), r)
            pygame.draw.rect(s, (60, 40, 20), r, 2)
        # Bordas
        pygame.draw.rect(s, (20, 20, 40), (0, 0, LARGURA, 16))
        pygame.draw.rect(s, (20, 20, 40), (0, ALTURA - 16, LARGURA, 16))
        pygame.draw.rect(s, (20, 20, 40), (0, 0, 16, ALTURA))
        pygame.draw.rect(s, (20, 20, 40), (LARGURA - 16, 0, 16, ALTURA))
        return s

    # ------------------------------------------------------------------
    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if self.dialogo.ativo:
                    self.dialogo.avancar()
                else:
                    self._tentar_interagir()
            elif event.key == pygame.K_s:
                self._salvar()

    def _tentar_interagir(self) -> None:
        coletado = verificar_coleta(
            self.player.rect, self.itens, self.inventario
        )
        if coletado:
            qtd = self.inventario.quantidade(coletado)
            hud.notificar(f"+ {coletado}  (total: {qtd})")

    def _salvar(self) -> None:
        hud.notificar("Jogo salvo!")
        # TODO: serializar estado em arquivo JSON

    # ------------------------------------------------------------------
    def update(self) -> None:
        teclas = pygame.key.get_pressed()
        if not self.dialogo.ativo:
            if teclas[pygame.K_LEFT]:
                self.player.mover("esquerda", self.colisoes)
            elif teclas[pygame.K_RIGHT]:
                self.player.mover("direita", self.colisoes)
            elif teclas[pygame.K_UP]:
                self.player.mover("cima", self.colisoes)
            elif teclas[pygame.K_DOWN]:
                self.player.mover("baixo", self.colisoes)

        self.dialogo.atualizar()

    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self._fundo, (0, 0))

        for item in self.itens:
            item.desenhar(surface)

        self.player.desenhar(surface)

        # HUD
        hud.hud_jogador(surface,
                         self._hp, self._hp_max,
                         self._xp, self._xp_max,
                         self._nivel)

        # Contadores de itens coletados
        y = 75
        for nome, qtd in self.inventario.itens().items():
            hud.mostrar_contador_item(surface, nome, qtd, x=10, y=y)
            y += 18

        # Dica de teclas
        hud.texto(surface,
                  "← ↑ → ↓ mover  |  Espaço interagir  |  S salvar",
                  LARGURA // 2 - 240, ALTURA - 14,
                  cor=(150, 150, 150), fonte="sm")

        hud.desenhar_notificacoes(surface)
        self.dialogo.desenhar(surface)