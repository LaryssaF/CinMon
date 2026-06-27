# main.py  —  Ponto de entrada do CinMon (refatorado)
# ─────────────────────────────────────────────────────────────────────────────
# Mudanças em relação ao jogo original:
#
#  1. Loop principal com clock.tick(FPS) — sem time.sleep() no fluxo de jogo.
#  2. Texto via pygame.font — sem colagem de imagens de letras.
#  3. Diálogo não-bloqueante com efeito "typewriter".
#  4. HUD de itens atualizado em tempo real (canto superior direito).
#  5. Coleta de itens com notificação flutuante.
#  6. Estrutura em módulos: core/, entities/, ui/, scenes/.
#  7. Padrão State (GerenciadorCenas) para trocar entre telas.
# ─────────────────────────────────────────────────────────────────────────────

import pygame
import sys
import os
import json
from pathlib import Path

# ── Bootstrap do Pygame ───────────────────────────────────────────────────────
pygame.init()
pygame.mixer.init()

from core.config import LARGURA, ALTURA, FPS, POS_INICIAL, BRANCO, PRETO

janela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption('CinMón')
clock = pygame.time.Clock()

# ── Importações dos módulos legados (imagens, etc.) ──────────────────────────
# Mantemos a compatibilidade com os assets existentes.
sys.path.insert(0, str(Path(__file__).parent.parent))  # pasta raiz do projeto

try:
    import imagens as _imagens
    _imagens.carregar()
    USANDO_ASSETS_REAIS = True
except Exception as e:
    print(f'[AVISO] Não foi possível carregar assets: {e}')
    USANDO_ASSETS_REAIS = False

# ── Módulos refatorados ───────────────────────────────────────────────────────
from ui.hud import inicializar as inicializar_hud, texto
from ui.dialogo import GerenciadorDialogo
from entities.player import Player
from entities.item import ItemMapa, Inventario
from scenes.gerenciador import GerenciadorCenas
from scenes.exploracao import CenaExploracao


# ── Inicialização da HUD (fontes) ─────────────────────────────────────────────
inicializar_hud()


# ── Utilitários de save ───────────────────────────────────────────────────────
if getattr(sys, 'frozen', False):
    _PASTA = Path(sys.executable).parent
else:
    _PASTA = Path(__file__).parent

ARQUIVO_SAVE = _PASTA / 'savegame.json'


def salvar_jogo(player: Player, inventario: Inventario):
    dados = {
        'x': int(player.x),
        'y': int(player.y),
        'inventario': inventario.para_lista(),
    }
    with open(ARQUIVO_SAVE, 'w') as f:
        json.dump(dados, f, indent=2)
    print('Jogo salvo.')


def carregar_jogo() -> dict | None:
    if ARQUIVO_SAVE.exists():
        with open(ARQUIVO_SAVE) as f:
            return json.load(f)
    return None


# ── Construção dos objetos de jogo ────────────────────────────────────────────

def _imagem_placeholder(w: int, h: int, cor: tuple) -> pygame.Surface:
    s = pygame.Surface((w, h))
    s.fill(cor)
    return s


def _montar_imagens_player() -> dict:
    """
    Usa os assets reais se disponíveis, senão cria placeholders coloridos.
    """
    if USANDO_ASSETS_REAIS:
        return {
            'frente':           _imagens.frente,
            'atras':            _imagens.atras,
            'direita':          _imagens.direita,
            'esquerda':         _imagens.esquerda,
            'andando_frente1':  getattr(_imagens, 'andando_frente1',  _imagens.frente),
            'andando_frente2':  getattr(_imagens, 'andando_frente2',  _imagens.frente),
            'andando_atras1':   getattr(_imagens, 'andando_atras1',   _imagens.atras),
            'andando_atras2':   getattr(_imagens, 'andando_atras2',   _imagens.atras),
            'andando_direita1': getattr(_imagens, 'andando_direita1', _imagens.direita),
            'andando_direita2': getattr(_imagens, 'andando_direita2', _imagens.direita),
            'andando_esquerda1':getattr(_imagens, 'andando_esquerda1',_imagens.esquerda),
            'andando_esquerda2':getattr(_imagens, 'andando_esquerda2',_imagens.esquerda),
        }
    # placeholders
    base = _imagem_placeholder(64, 64, (80, 120, 200))
    return {k: base for k in (
        'frente','atras','direita','esquerda',
        'andando_frente1','andando_frente2',
        'andando_atras1','andando_atras2',
        'andando_direita1','andando_direita2',
        'andando_esquerda1','andando_esquerda2',
    )}


def _montar_fundo() -> pygame.Surface:
    if USANDO_ASSETS_REAIS:
        return _imagens.cenario4
    s = pygame.Surface((LARGURA, ALTURA))
    s.fill((40, 80, 40))
    return s


def _montar_objetos_colisao() -> list[pygame.Rect]:
    """
    Retorna os rects de colisão do cenário inicial (cenário 4 – lab do Iyoda).
    Usa os objetos legados quando disponíveis.
    """
    if USANDO_ASSETS_REAIS:
        import objetos
        return [
            objetos.ioda4,
            objetos.mesa4,
            objetos.crachabol1_4,
            objetos.crachabol2_4,
            objetos.crachabol3_4,
        ]
    # placeholder: algumas paredes de exemplo
    return [
        pygame.Rect(0,   0,   LARGURA, 16),   # teto
        pygame.Rect(0,   ALTURA-16, LARGURA, 16),  # chão
        pygame.Rect(0,   0,   16, ALTURA),    # parede E
        pygame.Rect(LARGURA-16, 0, 16, ALTURA),  # parede D
        pygame.Rect(400, 100, 100, 64),       # obstáculo central
    ]


def _montar_itens_mapa(inventario: Inventario) -> list[ItemMapa]:
    """
    Itens coletáveis espalhados pelo cenário inicial.
    Em produção, esses dados viriam de um arquivo de nível (JSON/Tiled).
    """
    if USANDO_ASSETS_REAIS:
        img_crach = pygame.transform.scale(_imagens.crachabola, (32, 32))
        img_pot   = pygame.transform.scale(_imagens.potion,     (32, 32)) \
                    if hasattr(_imagens, 'potion') \
                    else _imagem_placeholder(32, 32, (200, 80, 80))
    else:
        img_crach = _imagem_placeholder(32, 32, (255, 200, 0))
        img_pot   = _imagem_placeholder(32, 32, (200, 80, 80))

    return [
        ItemMapa('crachabola', img_crach, x=300, y=200),
        ItemMapa('crachabola', img_crach, x=500, y=300),
        ItemMapa('potion',     img_pot,   x=700, y=200),
    ]


def _montar_npcs() -> list[dict]:
    """NPCs com falas (simplificado; produção usaria dados externos)."""
    return [
        {
            'rect': pygame.Rect(448, 0, 64, 64),   # Prof. Iyoda
            'falas': [
                'Olá! Sou o Professor Iyoda.',
                'Bem-vindo ao laboratório CIn!',
                'Colete as crachabolas e escolha seu CinMon.',
            ],
        },
    ]


# ── Montagem da cena inicial ──────────────────────────────────────────────────

inventario = Inventario()
save = carregar_jogo()
px, py = POS_INICIAL
if save:
    px = save.get('x', px)
    py = save.get('y', py)
    inv_dados = save.get('inventario', [])
    for nome, qtd in inv_dados:
        inventario.adicionar(nome, qtd)

player = Player(px, py, _montar_imagens_player())
fundo  = _montar_fundo()
objetos = _montar_objetos_colisao()
itens   = _montar_itens_mapa(inventario)
npcs    = _montar_npcs()

cena_inicial = CenaExploracao(
    fundo=fundo,
    player=player,
    objetos=objetos,
    itens=itens,
    inventario=inventario,
    npcs=npcs,
)

gerenciador = GerenciadorCenas(cena_inicial)


# ── Loop principal ─────────────────────────────────────────────────────────────
print('CinMon iniciado. Use as setas para mover, Espaço para interagir, S para salvar.')

rodando = True
while rodando:
    dt = clock.tick(FPS) / 1000.0

    # ── Eventos ───────────────────────────────────────────────────────────────
    eventos = pygame.event.get()
    for ev in eventos:
        if ev.type == pygame.QUIT:
            rodando = False
        elif ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_s:
                salvar_jogo(player, inventario)

    # ── Troca de cena ─────────────────────────────────────────────────────────
    proxima = gerenciador.cena_atual.proxima_cena()
    if proxima:
        gerenciador.trocar(proxima)

    # ── Atualização ───────────────────────────────────────────────────────────
    gerenciador.processar_eventos(eventos)
    gerenciador.atualizar(dt)

    # ── Renderização ──────────────────────────────────────────────────────────
    janela.fill(PRETO)
    gerenciador.desenhar(janela)

    pygame.display.flip()

pygame.quit()
sys.exit()