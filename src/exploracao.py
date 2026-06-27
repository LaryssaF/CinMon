# scenes/exploracao.py
# Cena de exploração do mapa: movimento do player, coleta de itens,
# interação com NPCs e exibição de contador em tempo real.

import pygame
from scenes.gerenciador import Cena
from entities.player import Player
from entities.item import ItemMapa, Inventario, verificar_coleta
from ui.hud import (
    texto, mostrar_contador_item, mostrar_dialogo,
    desenhar_caixa_dialogo, NotificacaoFlutuante
)
from ui.dialogo import GerenciadorDialogo
from core.config import BRANCO, AMARELO, CINZA_CL, PRETO


class CenaExploracao(Cena):
    """
    Cena de exploração genérica.

    Parâmetros
    ----------
    fundo       : Surface do cenário
    player      : instância de Player
    objetos     : lista de pygame.Rect que bloqueiam movimento
    itens       : lista de ItemMapa disponíveis no cenário
    inventario  : Inventario compartilhado entre cenas
    npcs        : lista de dicts {'rect': Rect, 'falas': [str]}
    proxima_fn  : callable(player, inventario) → Cena | None
                  Chamado a cada frame; retorna a próxima cena ou None.
    """

    def __init__(self, fundo: pygame.Surface, player: Player,
                 objetos: list[pygame.Rect],
                 itens: list[ItemMapa],
                 inventario: Inventario,
                 npcs: list[dict] | None = None,
                 proxima_fn=None):
        self.fundo = fundo
        self.player = player
        self.objetos = objetos
        self.itens = itens
        self.inventario = inventario
        self.npcs = npcs or []
        self._proxima_fn = proxima_fn
        self._proxima: Cena | None = None

        self.dialogo = GerenciadorDialogo()
        self._notificacoes: list[NotificacaoFlutuante] = []

        # teclas: evita repetição de input no mesmo frame
        self._tecla_espaco_anterior = False
        self._movendo = False

        # item mais relevante para mostrar no HUD (o último coletado)
        self._ultimo_item: str | None = None
        self._contador_hud: dict[str, int] = {}   # espelho do inventário

    # ── Cena interface ───────────────────────────────────────────────────────

    def proxima_cena(self):
        return self._proxima

    def processar_eventos(self, eventos: list[pygame.event.Event]):
        for ev in eventos:
            if ev.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit

    def atualizar(self, dt: float):
        tecla = pygame.key.get_pressed()

        # ─ Diálogo ativo: só avança com Espaço ─────────────────────────────
        espaco_agora = bool(tecla[pygame.K_SPACE])
        espaco_pressionado = espaco_agora and not self._tecla_espaco_anterior
        self._tecla_espaco_anterior = espaco_agora

        if self.dialogo.ativo:
            self.dialogo.atualizar()
            if espaco_pressionado:
                self.dialogo.avancar()
            # bloqueia movimento enquanto dialogo ativo
            return

        # ─ Movimento ────────────────────────────────────────────────────────
        objetos_colisao = [o for o in self.objetos]
        moveu = False
        if tecla[pygame.K_RIGHT]:
            moveu = self.player.mover('direita', objetos_colisao)
        elif tecla[pygame.K_LEFT]:
            moveu = self.player.mover('esquerda', objetos_colisao)
        elif tecla[pygame.K_UP]:
            moveu = self.player.mover('cima', objetos_colisao)
        elif tecla[pygame.K_DOWN]:
            moveu = self.player.mover('baixo', objetos_colisao)

        # ─ Interação (Espaço) ────────────────────────────────────────────────
        if espaco_pressionado:
            self._tentar_interagir()

        # ─ Coleta automática por contato ────────────────────────────────────
        if moveu:
            self._verificar_coleta_automatica()

        # ─ Notificações flutuantes ───────────────────────────────────────────
        for n in self._notificacoes:
            n.atualizar()
        self._notificacoes = [n for n in self._notificacoes if n.ativa]

        # ─ Transição de cena ────────────────────────────────────────────────
        if self._proxima_fn:
            self._proxima = self._proxima_fn(self.player, self.inventario)

    def desenhar(self, surface: pygame.Surface):
        # fundo
        surface.blit(self.fundo, (0, 0))

        # itens no chão
        for item in self.itens:
            item.desenhar(surface)

        # player
        self.player.desenhar(surface)

        # notificações flutuantes
        for n in self._notificacoes:
            n.desenhar(surface)

        # HUD: contador de itens (canto superior direito)
        self._desenhar_hud_itens(surface)

        # diálogo inferior
        if self.dialogo.ativo:
            self.dialogo.desenhar(surface)

    # ── Interno ──────────────────────────────────────────────────────────────

    def _tentar_interagir(self):
        """Verifica interação com itens (por frente) e com NPCs."""
        frente = self.player.rect_frente()

        # coleta por interação
        nome_coletado = verificar_coleta(frente, self.itens, self.inventario)
        if nome_coletado:
            qtd = self.inventario.quantidade(nome_coletado)
            self.dialogo.falar(f'Você coletou {nome_coletado}! (Total: {qtd})')
            self._notificar(f'+1 {nome_coletado}', self.player.x, self.player.y - 20)
            self._ultimo_item = nome_coletado
            self._contador_hud = dict(self.inventario.itens())
            return

        # interação com NPCs
        for npc in self.npcs:
            if frente.colliderect(npc['rect']):
                for fala in npc.get('falas', []):
                    self.dialogo.falar(fala)
                return

    def _verificar_coleta_automatica(self):
        """
        Coleta itens que o player toca ao caminhar
        (sem precisar pressionar Espaço – útil para itens de passagem).
        """
        nome_coletado = verificar_coleta(
            self.player.rect, self.itens, self.inventario
        )
        if nome_coletado:
            qtd = self.inventario.quantidade(nome_coletado)
            self.dialogo.falar(f'Você pegou {nome_coletado}! (x{qtd})')
            self._notificar(f'+1 {nome_coletado}', self.player.x, self.player.y - 20)
            self._ultimo_item = nome_coletado
            self._contador_hud = dict(self.inventario.itens())

    def _notificar(self, msg: str, x: float, y: float):
        self._notificacoes.append(
            NotificacaoFlutuante(msg, int(x), int(y), AMARELO, 90)
        )

    def _desenhar_hud_itens(self, surface: pygame.Surface):
        """
        Exibe todos os itens do inventário no canto superior direito,
        atualizado em tempo real a cada frame.
        """
        itens_atuais = self.inventario.itens()
        if not itens_atuais:
            return
        y_base = 10
        for nome, qtd in itens_atuais.items():
            mostrar_contador_item(surface, nome, qtd, x=820, y=y_base)
            y_base += 26