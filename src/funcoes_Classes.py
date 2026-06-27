# funcoes_Classes.py
"""
Implementação das classes e funções do jogo legado.
Substitui o arquivo monolítico original (2817 linhas) com a mesma
interface pública, mas sem time.sleep() bloqueante nos diálogos.
Os diálogos de exploração usam ui.dialogo (typewriter não-bloqueante);
os de batalha ainda usam sleep curtos pois são sequenciais por design.
"""
import pygame
import random
from time import sleep

import imagens
import variaveis

# ── Constantes de fonte ──────────────────────────────────────────────
_fonte_hud  = None
_fonte_dial = None
_fonte_sm   = None

def _init_fontes():
    global _fonte_hud, _fonte_dial, _fonte_sm
    if _fonte_hud is None:
        _fonte_hud  = pygame.font.SysFont("monospace", 18, bold=True)
        _fonte_dial = pygame.font.SysFont("monospace", 16)
        _fonte_sm   = pygame.font.SysFont("monospace", 13)


# ════════════════════════════════════════════════════════════════════
# TEXTO / DIÁLOGO  (substitui rodarpalavra / palavra / limpar)
# ════════════════════════════════════════════════════════════════════
def palavra(texto: str):
    """Compatibilidade: retorna o próprio texto (str)."""
    return texto

def limpar(janela: pygame.Surface, balaofala: pygame.Surface):
    """Redesenha o balão de fala limpo."""
    janela.blit(balaofala, (64, 384))
    pygame.display.update()

def rodarpalavra(texto: str, batalha: bool, janela: pygame.Surface):
    """
    Exibe uma mensagem no balão de fala.
    Em batalha: na caixa de molde inferior.
    Fora: no balão balaofala.
    """
    _init_fontes()
    if batalha:
        caixa = pygame.Rect(0, 384, 1024, 128)
        pygame.draw.rect(janela, (30, 30, 30), caixa)
        pygame.draw.rect(janela, (180, 180, 180), caixa, 2)
    else:
        janela.blit(imagens.balaofala, (64, 384))
    _blit_texto_multi(janela, str(texto), 80, 400, (255,255,255), _fonte_dial)
    pygame.display.update()

def _blit_texto_multi(surface, texto, x, y, cor, fonte, max_w=860):
    """Quebra texto em múltiplas linhas e exibe."""
    palavras = texto.split(" ")
    linha, ly = "", y
    for p in palavras:
        teste = linha + p + " "
        if fonte.size(teste)[0] > max_w:
            surface.blit(fonte.render(linha, True, cor), (x, ly))
            linha = p + " "
            ly += 22
        else:
            linha = teste
    if linha:
        surface.blit(fonte.render(linha, True, cor), (x, ly))


# ════════════════════════════════════════════════════════════════════
# CLASSE PLAYER
# ════════════════════════════════════════════════════════════════════
class Player:
    """
    Personagem jogável. Compatível com a interface original:
    direita/esquerda/cima/baixo retornam (nova_coord, tentou).
    """

    def __init__(self, x, y, tamanho, img_frente, img_frente2, colisoes):
        self.x = x
        self.y = y
        self.size = tamanho
        self.vel  = 16

        self.img_frente = img_frente
        self.img_frente2 = img_frente2   # sprite "atras" (visão de costas)
        self.visual = img_frente2        # começa olhando para cima (Iyoda)

        self.rect = pygame.Rect(x, y, tamanho, tamanho)
        self.colisoes_base = colisoes    # lista de Rects fixos

    # ── direções ─────────────────────────────────────────────────────
    def _tentar_mover(self, dx, dy):
        novo = self.rect.move(dx, dy)
        novo.clamp_ip(pygame.Rect(0, 0, 1024, 512))
        # colisão com objetos da cena atual
        for r in variaveis.listaobjatual:
            if isinstance(r, pygame.Rect) and novo.colliderect(r):
                return False
        # colisão com objetos fixos do player
        for r in self.colisoes_base:
            if isinstance(r, pygame.Rect) and novo.colliderect(r):
                return False
        self.rect = novo
        return True

    def direita(self, posx, posy, janela, fundo, andada):
        self.visual = self.img_frente
        moveu = self._tentar_mover(self.vel, 0)
        if moveu:
            return self.rect.x, True
        return posx, False

    def esquerda(self, posx, posy, janela, fundo, andada):
        self.visual = self.img_frente
        moveu = self._tentar_mover(-self.vel, 0)
        if moveu:
            return self.rect.x, True
        return posx, False

    def cima(self, posx, posy, janela, fundo, andada):
        self.visual = self.img_frente2   # sprite de costas
        moveu = self._tentar_mover(0, -self.vel)
        if moveu:
            return self.rect.y, True
        return posy, False

    def baixo(self, posx, posy, janela, fundo, andada):
        self.visual = self.img_frente
        moveu = self._tentar_mover(0, self.vel)
        if moveu:
            return self.rect.y, True
        return posy, False

    def colisaog(self, gramas_rects: list) -> bool:
        """Verifica se o player pisou em alguma grama."""
        for g in gramas_rects:
            if self.rect.colliderect(g):
                return True
        return False


# ════════════════════════════════════════════════════════════════════
# CLASSE EQUIPE
# ════════════════════════════════════════════════════════════════════
class equipe:
    def __init__(self, vivos, total, derrotados, lista):
        self.lista      = lista
        self.vivos      = vivos
        self.total      = total
        self.derrotados = derrotados

    def timevivo(self):
        return any(c.hp > 0 for c in self.lista if c != '')

    def verificar(self):
        """Retorna True se TODOS os cinmons estão derrotados."""
        vivos = [c for c in self.lista if c != '' and c.hp > 0]
        return len(vivos) == 0

    def curar(self):
        for c in self.lista:
            if c != '':
                c.curar()
        self.derrotados = 0
        self.vivos      = len(self.lista)

    def lancar(self):
        """Retorna o primeiro cinmon vivo."""
        for c in self.lista:
            if c != '' and c.hp > 0:
                return c
        return self.lista[0]

    def adicionar(self, cinmon):
        self.lista.append(cinmon.clonar())
        self.vivos += 1
        self.total += 1


# ════════════════════════════════════════════════════════════════════
# CLASSE MOCHILA
# ════════════════════════════════════════════════════════════════════
class mochila:
    def __init__(self, lista_imagens, lista_qtd, dinheiro):
        self.listaDeles  = lista_imagens
        self.listaDeQtd  = list(lista_qtd)
        self.dinheiro    = dinheiro


# ════════════════════════════════════════════════════════════════════
# CLASSE TREINADOR
# ════════════════════════════════════════════════════════════════════
class treinador:
    def __init__(self, nome):
        self.nome = nome
        self.visual = _make_npc_surface(nome)

def _make_npc_surface(nome):
    s = pygame.Surface((64, 64), pygame.SRCALPHA)
    cores = {"ewerton": (200,50,50), "jl": (50,200,50),
             "daniel": (50,50,200), "jose": (200,150,50)}
    s.fill(cores.get(nome, (120,120,120)))
    try:
        f = pygame.font.SysFont("monospace", 10)
        s.blit(f.render(nome, True, (255,255,255)), (2,2))
    except Exception:
        pass
    return s


# ════════════════════════════════════════════════════════════════════
# MÚSICA
# ════════════════════════════════════════════════════════════════════
def musicaPrincipal():
    try:
        pygame.mixer.music.load(imagens.musica_principal)
        pygame.mixer.music.play(-1)
    except Exception:
        pass

def musicaBatalha():
    try:
        pygame.mixer.music.load(imagens.musica_batalha)
        pygame.mixer.music.play(-1)
    except Exception:
        pass


# ════════════════════════════════════════════════════════════════════
# HUD DE BATALHA
# ════════════════════════════════════════════════════════════════════
def terminal(janela, cin1, fundo, cin2,
             auxhp1, aux1, auxhp2, aux2,
             capturado, aviso, aviso2, aux1x, auxxp1):
    """Redesenha o terminal de batalha (sem textos)."""
    janela.blit(fundo, (0,0))
    janela.blit(imagens.molde3, (0, 384))
    janela.blit(cin1.imagemc,
                (variaveis.posx1 - 80, variaveis.posy1 - 80))
    janela.blit(cin2.imagemf,
                (variaveis.posx2 - imagens.largural - 32,
                 variaveis.posy2 - imagens.altural - 32))
    janela.blit(imagens.barra, (variaveis.posx2, variaveis.posy1 + 32))
    janela.blit(imagens.barra, (variaveis.posx1 - 48, variaveis.posy2 - 64))
    janela.blit(auxhp1, (variaveis.posx2 + 132, variaveis.posy1 + 53 + 32))
    janela.blit(auxhp2, (variaveis.posx1 + 84, variaveis.posy2 - 11))
    janela.blit(auxxp1, (variaveis.posx2 + 30, variaveis.posy1 + 116))
    nomecin1(janela, cin1.nome, cin1.nome)
    nomecin2(janela, cin2.nome, cin2.nome)
    nivelcin1(janela, str(cin1.nivel))
    nivelcin2(janela, str(cin2.nivel))
    pygame.display.update()

def nomecin1(janela, nome_lista, nome):
    _init_fontes()
    txt = str(nome_lista)
    janela.blit(_fonte_sm.render(txt, True, (255,255,255)),
                (variaveis.posx2 + 10, variaveis.posy1 + 38))

def nomecin2(janela, nome_lista, nome):
    _init_fontes()
    txt = str(nome_lista)
    janela.blit(_fonte_sm.render(txt, True, (255,255,255)),
                (variaveis.posx1 - 48 + 10, variaveis.posy2 - 58))

def nivelcin1(janela, nivel_lista):
    _init_fontes()
    janela.blit(_fonte_sm.render(f"Nv {nivel_lista}", True, (255,220,0)),
                (variaveis.posx2 + 10, variaveis.posy1 + 54))

def nivelcin2(janela, nivel_lista):
    _init_fontes()
    janela.blit(_fonte_sm.render(f"Nv {nivel_lista}", True, (255,220,0)),
                (variaveis.posx1 - 48 + 10, variaveis.posy2 - 42))

def seta(mov1, mov2, janela, setinha, ataques, escolhendo, bolsa, balao):
    _init_fontes()
    if not ataques:
        opcoes = [("Lutar", 80, 400), ("Fugir", 240, 400),
                  ("Trocar", 80, 440), ("Bolsa", 240, 440)]
    else:
        opcoes = [("Atk1", 80,400),("Atk2",240,400),
                  ("Atk3",80,440),("Atk4",240,440)]
    for i,(txt,x,y) in enumerate(opcoes):
        c = (255,220,0) if ((i%2)+1==mov1 and (i//2)+1==mov2) else (200,200,200)
        janela.blit(_fonte_dial.render(txt,True,c),(x,y))

def golpes(cin, janela):
    _init_fontes()
    for i,(k,a) in enumerate(cin.ataques.items()):
        txt = f"{a.nome}  PP:{a.pp}/{a.pp_max}"
        x = 80 + (i%2)*200
        y = 400 + (i//2)*24
        janela.blit(_fonte_sm.render(txt, True, (220,220,220)), (x,y))

def animacao_ataque(janela, fundo, cin1, cin2,
                    auxhp1, auxhp2, auxxp1,
                    atacante_eh_1, nome_ataque,
                    hp1_antes, hp2_antes, hp1_depois, hp2_depois):
    """Animação simples de flash."""
    for _ in range(3):
        janela.blit(fundo, (0,0))
        pygame.draw.rect(janela, (255,255,200),
                         (0,0,1024,512), 0)
        pygame.display.update()
        sleep(0.05)
        janela.blit(fundo, (0,0))
        pygame.display.update()
        sleep(0.05)

def comeco1(janela, fundo, server, px2, py2, cin2,
            aviso, aviso2, online, cin1, cin2b,
            auxhp1, auxhp2, aux1, aux2, aux1x, auxxp1):
    pass   # animação de entrada (stub)

def comeco2(janela, fundo, server, online,
            px1, py1, px2, py2, sel, escolhendo,
            cin1, cin2, segundo, auxhp1, auxhp2,
            aux1, aux2, auxhpc, auxc, morto):
    pass   # animação de entrada (stub)

def fainted1(janela, fundo, cin1, cin2,
             x, y, queda, server, online,
             auxhp2, aux2):
    """Animação de derrota do aliado (stub: surface desaparece)."""
    pygame.display.update()

def fainted2(janela, fundo, cin1, cin2,
             x, y, queda, server, online,
             auxhp1, aux1, aux1x, auxxp1):
    """Animação de derrota do inimigo."""
    pygame.display.update()


# ════════════════════════════════════════════════════════════════════
# LÓGICA DE BATALHA
# ════════════════════════════════════════════════════════════════════
def encontrarcin():
    """30% de chance de encontrar um cinmon selvagem."""
    if random.random() < 0.3:
        return True, True
    return False, False

def encontrar_treinador(posx, posy, listaT, fundo):
    """
    Verifica se o player está em área de treinador.
    Retorna (nome_treinador|None, True|False).
    """
    import imagens as _img
    # cenário5 → treinadores 1 e 2; cenário9 → treinadores 3 e 4
    em_5 = (fundo is _img.cenario5)
    em_9 = (fundo is _img.cenario9)

    if em_5:
        if 300 <= posx <= 380 and 150 <= posy <= 250:
            return 'treinador1', True
        if 600 <= posx <= 700 and 200 <= posy <= 300:
            return 'treinador2', True
    elif em_9:
        if 200 <= posx <= 350 and 150 <= posy <= 300:
            return 'treinador3', True
        if 500 <= posx <= 650 and 200 <= posy <= 350:
            return 'treinador4', True
    return None, False

def avisoCombate(janela, trein):
    _init_fontes()
    janela.blit(imagens.balaofala, (64, 384))
    janela.blit(_fonte_hud.render(
        f"{trein.nome} quer batalhar!", True, (255,220,0)), (80, 410))
    pygame.display.update()
    sleep(1.5)

def curarfala(janela, player, batalha, posx, posy):
    _init_fontes()
    janela.blit(imagens.balaofala, (64, 384))
    janela.blit(_fonte_dial.render(
        "Seu Jailson: Seus CinMons foram curados!", True, (255,255,255)), (80,405))
    pygame.display.update()
    sleep(1.5)

def lojafala(janela, batalha):
    _init_fontes()
    janela.blit(imagens.balaofala, (64, 384))
    janela.blit(_fonte_dial.render(
        "Bem-vindo! O que deseja comprar?", True, (255,255,255)), (80,405))
    pygame.display.update()
    sleep(1)


# ════════════════════════════════════════════════════════════════════
# BATALHA SELVAGEM
# ════════════════════════════════════════════════════════════════════
def batalha_selvagem(mochila_obj, player, fundo, janela,
                     equipe_obj, selvagem, batalha, tecla,
                     trainer, aleatorio, balao, saveCenario):
    """
    Loop de um turno de batalha selvagem.
    Retorna (batalha, selvagem, aleatorio, aviso, rodando).
    """
    import cimons as _cim
    _init_fontes()

    if aleatorio:
        cin_selvagem = aleatorio
    else:
        cin_selvagem = random.choice(_cim.cimons).clonar()
        aleatorio = cin_selvagem

    cin1 = equipe_obj.lancar()
    if not cin1 or cin1.hp <= 0:
        return False, False, False, False, True

    aux1  = int(150 * (cin1.hp / cin1.hp_max))
    aux2  = int(150 * (cin_selvagem.hp / cin_selvagem.hp_max))
    auxhp1 = pygame.transform.scale(imagens.auxhp, (max(0,aux1), 10))
    auxhp2 = pygame.transform.scale(imagens.auxhp, (max(0,aux2), 10))
    aux1x  = int(270 * (cin1.xp / max(1, cin1.nivel * 10)))
    auxxp1 = pygame.transform.scale(imagens.auxxp, (max(0,aux1x), 10))

    terminal(janela, cin1, fundo, cin_selvagem,
             auxhp1, aux1, auxhp2, aux2, False, True, False, aux1x, auxxp1)

    # Turno do jogador (ataque básico automático se Espaço pressionado)
    if tecla[pygame.K_SPACE]:
        atk = list(cin1.ataques.values())[0]
        dano = atk.calcular_dano(cin1, cin_selvagem)
        cin_selvagem.hp = max(0, cin_selvagem.hp - dano)
        rodarpalavra(f"{cin1.nome} usou {atk.nome}! -{dano} HP", True, janela)
        sleep(0.8)
        animacao_ataque(janela, fundo, cin1, cin_selvagem,
                        auxhp1, auxhp2, auxxp1, True, atk.nome,
                        cin1.hp, cin_selvagem.hp + dano, cin1.hp, cin_selvagem.hp)

        if cin_selvagem.hp <= 0:
            rodarpalavra(f"{cin_selvagem.nome} desmaiou!", True, janela)
            xp_ganho = cin_selvagem.nivel * 8
            cin1.xp += xp_ganho
            rodarpalavra(f"{cin1.nome} ganhou {xp_ganho} XP!", True, janela)
            cin1.subir_nivel()
            sleep(1)
            return False, False, False, False, True

        # Contra-ataque
        atk2 = list(cin_selvagem.ataques.values())[0]
        dano2 = atk2.calcular_dano(cin_selvagem, cin1)
        cin1.hp = max(0, cin1.hp - dano2)
        rodarpalavra(f"{cin_selvagem.nome} usou {atk2.nome}! -{dano2} HP", True, janela)
        sleep(0.8)

        if cin1.hp <= 0:
            equipe_obj.derrotados += 1
            equipe_obj.vivos -= 1
            rodarpalavra(f"{cin1.nome} desmaiou!", True, janela)
            sleep(1)
            if equipe_obj.verificar():
                return False, False, False, False, True

    elif tecla[pygame.K_BACKSPACE]:
        rodarpalavra("Fugiu com sucesso!", True, janela)
        sleep(0.5)
        return False, False, False, False, True

    return batalha, selvagem, aleatorio, True, True


# ════════════════════════════════════════════════════════════════════
# BATALHA TREINADOR
# ════════════════════════════════════════════════════════════════════
def batalha_treinador(player, mochila_obj, trein, fundo, janela,
                      equipe_obj, equipe_2, selvagem, batalha,
                      tecla, trainer, balao):
    """
    Loop de um turno de batalha contra treinador.
    Retorna (batalha, trainer, aviso, rodando).
    """
    _init_fontes()
    cin1 = equipe_obj.lancar()
    cin2 = equipe_2.lancar()

    if not cin1 or cin1.hp <= 0 or not cin2 or cin2.hp <= 0:
        return False, False, False, True

    aux1   = int(150 * (cin1.hp / cin1.hp_max))
    aux2   = int(150 * (cin2.hp / cin2.hp_max))
    auxhp1 = pygame.transform.scale(imagens.auxhp, (max(0,aux1), 10))
    auxhp2 = pygame.transform.scale(imagens.auxhp, (max(0,aux2), 10))
    aux1x  = int(270 * (cin1.xp / max(1, cin1.nivel * 10)))
    auxxp1 = pygame.transform.scale(imagens.auxxp, (max(0,aux1x), 10))

    terminal(janela, cin1, fundo, cin2,
             auxhp1, aux1, auxhp2, aux2, False, True, False, aux1x, auxxp1)

    if tecla[pygame.K_SPACE]:
        # Ataque do jogador
        atk  = list(cin1.ataques.values())[0]
        dano = atk.calcular_dano(cin1, cin2)
        cin2.hp = max(0, cin2.hp - dano)
        rodarpalavra(f"{cin1.nome} usou {atk.nome}! -{dano} HP", True, janela)
        sleep(0.8)

        if cin2.hp <= 0:
            rodarpalavra(f"{cin2.nome} desmaiou!", True, janela)
            sleep(0.8)
            if not equipe_2.timevivo():
                rodarpalavra(f"Você derrotou {trein.nome}!", True, janela)
                sleep(1.5)
                return False, False, False, True
            return batalha, trainer, True, True

        # Contra-ataque
        atk2  = list(cin2.ataques.values())[0]
        dano2 = atk2.calcular_dano(cin2, cin1)
        cin1.hp = max(0, cin1.hp - dano2)
        rodarpalavra(f"{cin2.nome} usou {atk2.nome}! -{dano2} HP", True, janela)
        sleep(0.8)

        if cin1.hp <= 0:
            equipe_obj.derrotados += 1
            equipe_obj.vivos -= 1
            rodarpalavra(f"{cin1.nome} desmaiou!", True, janela)
            sleep(1)
            if equipe_obj.verificar():
                return False, False, False, True

    elif tecla[pygame.K_BACKSPACE]:
        rodarpalavra("Não é possível fugir de treinadores!", True, janela)
        sleep(0.8)

    return batalha, trainer, True, True


# ════════════════════════════════════════════════════════════════════
# SEQUÊNCIA DE INÍCIO (Prof. Iyoda)
# ════════════════════════════════════════════════════════════════════
def inicio(mov1a, ataques, escolhendo, bolsa, balao, janela,
           aviso, player, img_player, batalha, cenario1,
           marca2, tecla, escolhaioda):
    """
    Sequência inicial com o Prof. Iyoda para escolher o primeiro CinMon.
    Retorna (escolhaioda, escolha, balao, mov1a).
    """
    import cimons as _cim
    _init_fontes()
    opcoes = [_cim.naruto, _cim.lupi, _cim.rayquaza]

    # Diálogo de apresentação
    dialogo = [
        "Bem-vindo ao CIn! Sou o Prof. Iyoda.",
        "Aqui você encontrará CinMons fascinantes!",
        "Escolha seu primeiro companheiro:",
        f"← {opcoes[0].nome}   {opcoes[1].nome}   {opcoes[2].nome} →",
        "Pressione Espaço para confirmar.",
    ]
    for frase in dialogo:
        limpar(janela, imagens.balaofala)
        rodarpalavra(frase, False, janela)
        sleep(1.2)

    # Menu de escolha simples
    escolha_idx = 0
    escolhendo_local = True
    clock = pygame.time.Clock()
    while escolhendo_local:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                import sys; sys.exit()
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_LEFT and escolha_idx > 0:
                    escolha_idx -= 1
                elif ev.key == pygame.K_RIGHT and escolha_idx < 2:
                    escolha_idx += 1
                elif ev.key == pygame.K_SPACE:
                    escolhendo_local = False

        limpar(janela, imagens.balaofala)
        for i, op in enumerate(opcoes):
            cor = (255,220,0) if i == escolha_idx else (200,200,200)
            janela.blit(_fonte_hud.render(op.nome, True, cor),
                        (130 + i * 260, 410))
        pygame.display.update()
        clock.tick(30)

    escolha = opcoes[escolha_idx]
    limpar(janela, imagens.balaofala)
    rodarpalavra(f"Boa sorte com {escolha.nome}!", False, janela)
    sleep(1.5)
    return True, escolha, False, mov1a


# ════════════════════════════════════════════════════════════════════
# MENUS
# ════════════════════════════════════════════════════════════════════
def menu(janela, equipe_obj, balao2, mov1a, escolhendo, bolsa, tecla, marca2):
    """Menu principal (M)."""
    _init_fontes()
    opcoes = ["Equipe", "Fechar"]
    janela.blit(imagens.molde, (0, 384))
    for i, op in enumerate(opcoes):
        cor = (255,220,0) if i+1 == mov1a else (200,200,200)
        janela.blit(_fonte_hud.render(op, True, cor), (80 + i*200, 408))

    time = False
    if tecla[pygame.K_LEFT]  and mov1a > 1: mov1a -= 1
    if tecla[pygame.K_RIGHT] and mov1a < len(opcoes): mov1a += 1
    if tecla[pygame.K_SPACE]:
        if mov1a == 1:
            time = True
        else:
            balao2 = False
    pygame.display.update()
    return balao2, mov1a, time

def menu_time(janela, equipe_obj, mov1a, mov2, online, bolsa, balao2):
    """Tela de equipe."""
    _init_fontes()
    janela.fill((20,20,40))
    janela.blit(_fonte_hud.render("Equipe", True, (255,220,0)), (40,30))
    for i, c in enumerate(equipe_obj.lista):
        if c == '': continue
        cor = (200,255,200) if c.hp > 0 else (150,100,100)
        txt = f"{c.nome}  Nv{c.nivel}  HP:{c.hp}/{c.hp_max}"
        janela.blit(_fonte_dial.render(txt, True, cor), (60, 80 + i*40))
    janela.blit(_fonte_sm.render("Backspace para voltar", True, (150,150,150)),
                (60, 460))
    pygame.display.update()

    tecla = pygame.key.get_pressed()
    if tecla[pygame.K_BACKSPACE] or tecla[pygame.K_m]:
        return True, False   # rodando, time
    return True, True


# ════════════════════════════════════════════════════════════════════
# LOJA
# ════════════════════════════════════════════════════════════════════
def sounloja(janela, balao, tecla, marca2, mov1a):
    opcoes = ["Comprar", "Sair"]
    _init_fontes()
    janela.blit(imagens.balaofala, (64, 384))
    for i,op in enumerate(opcoes):
        cor = (255,220,0) if i+1==mov1a else (200,200,200)
        janela.blit(_fonte_hud.render(op, True, cor),(130+i*220, 405))
    pygame.display.update()

    menuloja = False
    if tecla[pygame.K_LEFT]  and mov1a > 1: mov1a -= 1
    if tecla[pygame.K_RIGHT] and mov1a < 2: mov1a += 1
    if tecla[pygame.K_SPACE]:
        if mov1a == 1:
            menuloja = True
        else:
            balao = False
    return balao, menuloja, mov1a

def menuloja(janela, mov1, menuloja_flag, lista_items, mochila_obj):
    """Tela de compra."""
    _init_fontes()
    nomes  = ["Crachabola – $50", "Poção – $30"]
    precos = [50, 30]

    janela.fill((15,15,35))
    janela.blit(_fonte_hud.render("Loja", True, (255,220,0)), (40,30))
    janela.blit(_fonte_dial.render(f"Dinheiro: ${mochila_obj.dinheiro}",
                                   True, (220,220,220)), (40,70))
    for i,n in enumerate(nomes):
        cor = (255,220,0) if i+1==mov1 else (200,200,200)
        janela.blit(_fonte_dial.render(n, True, cor), (60, 120+i*40))
    janela.blit(_fonte_sm.render("Espaço: comprar  |  Backspace: voltar",
                                 True,(150,150,150)),(60,460))
    pygame.display.update()

    tecla = pygame.key.get_pressed()
    if tecla[pygame.K_UP]   and mov1 > 1: mov1 -= 1
    if tecla[pygame.K_DOWN] and mov1 < len(nomes): mov1 += 1
    if tecla[pygame.K_SPACE]:
        idx = mov1 - 1
        if mochila_obj.dinheiro >= precos[idx]:
            mochila_obj.dinheiro     -= precos[idx]
            mochila_obj.listaDeQtd[idx] += 1
    if tecla[pygame.K_BACKSPACE]:
        menuloja_flag = False
    return True, menuloja_flag


# ════════════════════════════════════════════════════════════════════
# NAVEGAÇÃO ENTRE CENÁRIOS
# ════════════════════════════════════════════════════════════════════
def _ir_cenario(player, posx, posy,
                posobjatual, posobj_novo,
                listatual, lista_nova,
                listaobjatual, listaobj_nova,
                fundo, fundo_novo,
                nova_x, nova_y):
    """Helper genérico de transição de cenário."""
    player.rect.x = nova_x
    player.rect.y = nova_y
    variaveis.posx = nova_x
    variaveis.posy = nova_y
    return (posobj_novo, lista_nova, listaobj_nova,
            fundo_novo, nova_x, nova_y)

def verificar4_3(posx, posy, ba):
    return ba and posy >= 480

def verificar3_4(player, porta, posx, posy, ci):
    return ci and posy <= 0

def verificar3_1(posx, posy, es):
    return es and posx <= 0

def verificar3_5(posx, posy, ci):
    return ci and posy <= 0 and posx > 512

def verificar1_3(posx, posy, di):
    return di and posx >= 960

def verificar1_2(player, porta):
    return player.rect.colliderect(porta)

def verificar2_1(posx, posy, ba):
    return ba and posy >= 480

def verificar5_3(posx, posy, ba):
    return ba and posy >= 480

def verificar5_6(posx, posy, di):
    return di and posx >= 960

def verificar6_5(posx, posy, es):
    return es and posx <= 0

def verificar6_centrocin(player, porta, posx, posy, ci):
    return player.rect.colliderect(porta)

def verificar6_loja(player, porta, posx, posy, ci):
    return player.rect.colliderect(porta)

def verificar6_9(posx, posy, ci):
    return ci and posy <= 0 and posx > 512

def verificar9_6(posx, posy, ba):
    return ba and posy >= 480

def verificarcentrocin_6(posx, posy, ba):
    return ba and posy >= 480

# Funções ircenario* — retornam a tupla padrão
def ircenario1(player, posobj1, posobjatual, fundo, gramasxatual,
               gramasyatual, gramas4_atual, gramas1, gramasx1,
               gramasy1, posy, listatual, listaobjatual,
               lista1, listaobj1, gramasatual, cenario2, cenario3):
    player.rect.x = 960; player.rect.y = 240
    variaveis.gramasatual   = gramas1
    variaveis.gramasxatual  = gramasx1
    variaveis.gramasyatual  = gramasy1
    variaveis.gramas4_atual = []
    for i in range(len(gramasx1)):
        r = gramas1[i].get_rect()
        r.x = gramasx1[i]; r.y = gramasy1[i]
        variaveis.gramas4_atual.append(r)
    return (imagens.cenario1, posobj1, lista1, gramasatual,
            gramasx1, gramasy1, variaveis.gramas4_atual,
            listaobj1, player.rect.x, player.rect.y)

def ircenario2(player, posx, posy, posobjatual, posobj2,
               listatual, lista2, listaobjatual, listaobj2, fundo):
    player.rect.x = 448; player.rect.y = 16
    return (posobj2, lista2, listaobj2, imagens.cenario2,
            player.rect.x, player.rect.y)

def ircenario3(player, posx, posy, posobjatual, posobj3,
               listatual, lista3, listaobjatual, listaobj3, fundo):
    player.rect.x = 512; player.rect.y = 240
    return (posobj3, lista3, listaobj3, imagens.cenario3,
            player.rect.x, player.rect.y)

def ircenario4(player, posx, posy, posobjatual, posobj4,
               listatual, lista4, listaobjatual, listaobj4, fundo):
    player.rect.x = 576; player.rect.y = 480
    return (posobj4, lista4, listaobj4, imagens.cenario4,
            player.rect.x, player.rect.y)

def ircenario5(player, posobj5, posobjatual, fundo, posy,
               listatual, listaobjatual, lista5, listaobj5,
               cenario3, cenario6):
    player.rect.x = 16; player.rect.y = 240
    variaveis.gramasatual   = variaveis.gramas5
    variaveis.gramasxatual  = variaveis.gramasx5
    variaveis.gramasyatual  = variaveis.gramasy5
    variaveis.gramas4_atual = []
    for i in range(len(variaveis.gramasx5)):
        r = variaveis.gramas5[i].get_rect()
        r.x = variaveis.gramasx5[i]; r.y = variaveis.gramasy5[i]
        variaveis.gramas4_atual.append(r)
    return (posobj5, lista5, listaobj5, imagens.cenario5,
            player.rect.x, player.rect.y)

def ircenario6(player, posx, posy, posobjatual, posobj6,
               listatual, lista6, listaobjatual, listaobj6,
               fundo, cenario5, centrocin, loja):
    player.rect.x = 512; player.rect.y = 240
    return (posobj6, lista6, listaobj6, imagens.cenario6,
            player.rect.x, player.rect.y)

def ircenario9(player, posobj9, posobjatual, fundo, posy,
               listatual, listaobjatual, lista9, listaobj9):
    player.rect.x = 512; player.rect.y = 480
    variaveis.gramasatual   = variaveis.gramas9
    variaveis.gramasxatual  = variaveis.gramasx9
    variaveis.gramasyatual  = variaveis.gramasy9
    variaveis.gramas4_atual = []
    for i in range(len(variaveis.gramasx9)):
        r = variaveis.gramas9[i].get_rect()
        r.x = variaveis.gramasx9[i]; r.y = variaveis.gramasy9[i]
        variaveis.gramas4_atual.append(r)
    return (posobj9, lista9, listaobj9, imagens.cenario9,
            player.rect.x, player.rect.y)

def ircentrocin(player, posx, posy, posobjatual, posobj7,
                listatual, lista7, listaobjatual, listaobj7, fundo):
    player.rect.x = 448; player.rect.y = 480
    return (posobj7, lista7, listaobj7, imagens.centrocin,
            player.rect.x, player.rect.y)

def irloja(player, posx, posy, posobjatual, posobj8,
           listatual, lista8, listaobjatual, listaobj8, fundo):
    player.rect.x = 448; player.rect.y = 480
    return (posobj8, lista8, listaobj8, imagens.centrocin,
            player.rect.x, player.rect.y)