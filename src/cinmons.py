# cimons.py
"""
Definição de todos os CinMons.
Cada instância tem: nome, hp_base, ataque_base, defesa_base,
tipo, ataques, nivel, xp e sprites.
"""
import pygame
import random


# ── Classe de Ataque ────────────────────────────────────────────────
class Ataque:
    def __init__(self, nome, poder, tipo, efeito="dano", pp=15):
        self.nome   = nome
        self.poder  = poder
        self.tipo   = tipo
        self.efeito = efeito   # "dano" | "buff"
        self.pp     = pp
        self.pp_max = pp

    def efetivo(self, alvo):
        """Retorna multiplicador de efetividade (2, 1 ou 0.5)."""
        vantagens = {
            "fogo":    ["planta"],
            "agua":    ["fogo"],
            "planta":  ["agua"],
            "eletrico":["agua"],
            "normal":  [],
        }
        desvantagens = {
            "fogo":    ["agua"],
            "agua":    ["planta", "eletrico"],
            "planta":  ["fogo"],
            "eletrico":["planta"],
            "normal":  [],
        }
        tipo_alvo = getattr(alvo, "tipo", "normal")
        if tipo_alvo in vantagens.get(self.tipo, []):
            return 2
        if tipo_alvo in desvantagens.get(self.tipo, []):
            return 0.5
        return 1

    def calcular_dano(self, atacante, defensor):
        efet = self.efetivo(defensor)
        dano = int(self.poder * (atacante.nivel / 5) * efet
                   * (random.uniform(0.85, 1.0)))
        return max(1, dano)


# ── Classe CinMon ───────────────────────────────────────────────────
class CinMon:
    def __init__(self, nome, hp_base, atq_base, def_base, tipo, ataques_lista):
        self.nome      = nome
        self.hp_base   = hp_base
        self.atq_base  = atq_base
        self.def_base  = def_base
        self.tipo      = tipo

        self.nivel  = 1
        self.xp     = 0

        self.hp_max = hp_base
        self.hp     = hp_base
        self.ataque = atq_base
        self.defesa = def_base

        # ataques: dict {'ataque1': Ataque, ...}
        self.ataques = {f"ataque{i+1}": a for i, a in enumerate(ataques_lista[:4])}

        # sprites (carregados lazy)
        self._imagemf = None   # frente (batalha, inimigo)
        self._imagemc = None   # costas (batalha, aliado)
        self._mini    = None   # ícone pequeno (menu)

    # ── sprites com fallback ──────────────────────────────────────────
    def _make_placeholder(self, w, h, cor):
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        s.fill(cor)
        try:
            f = pygame.font.SysFont("monospace", 10)
            s.blit(f.render(self.nome, True, (255,255,255)), (2,2))
        except Exception:
            pass
        return s

    def _load_sprite(self, path, w, h, cor):
        try:
            img = pygame.image.load(path).convert_alpha()
            return pygame.transform.scale(img, (w, h))
        except Exception:
            return self._make_placeholder(w, h, cor)

    @property
    def imagemf(self):
        if self._imagemf is None:
            self._imagemf = self._load_sprite(
                f"assets/sprites/cinmons/{self.nome}_frente.png",
                80, 80, (100, 60, 20))
        return self._imagemf

    @property
    def imagemc(self):
        if self._imagemc is None:
            self._imagemc = self._load_sprite(
                f"assets/sprites/cinmons/{self.nome}_costas.png",
                80, 80, (60, 100, 20))
        return self._imagemc

    @property
    def mini(self):
        if self._mini is None:
            self._mini = self._load_sprite(
                f"assets/sprites/cinmons/{self.nome}_mini.png",
                40, 40, (80, 80, 80))
        return self._mini

    # ── progressão ───────────────────────────────────────────────────
    def subir_nivel(self):
        """Sobe de nível até esgotar XP acumulado."""
        subiu = False
        while self.xp >= self.nivel * 10:
            self.xp   -= self.nivel * 10
            self.nivel += 1
            self.hp_max = int(self.hp_base  * (1 + self.nivel * 0.1))
            self.ataque = int(self.atq_base * (1 + self.nivel * 0.08))
            self.defesa = int(self.def_base * (1 + self.nivel * 0.06))
            subiu = True
        if subiu:
            self.hp = self.hp_max
        return subiu, None, self   # compatível com código legado

    def curar(self):
        self.hp = self.hp_max
        for a in self.ataques.values():
            a.pp = a.pp_max

    def clonar(self):
        c = CinMon(self.nome, self.hp_base, self.atq_base,
                   self.def_base, self.tipo,
                   list(self.ataques.values()))
        c.nivel  = self.nivel
        c.xp     = self.xp
        c.hp_max = self.hp_max
        c.hp     = self.hp
        c.ataque = self.ataque
        c.defesa = self.defesa
        return c


# ── Instâncias dos CinMons do jogo ───────────────────────────────────
naruto = CinMon("naruto",  40, 12, 8,  "normal",
    [Ataque("rasenshuriken", 18, "normal"),
     Ataque("clones", 10, "normal", "buff")])

lupi = CinMon("lupi",     45, 14, 10, "normal",
    [Ataque("mordida", 15, "normal"),
     Ataque("uivo",     8, "normal", "buff")])

rayquaza = CinMon("rayquaza", 60, 20, 12, "normal",
    [Ataque("hyper beam",   25, "normal"),
     Ataque("dragão", 20, "normal"),
     Ataque("vento", 12, "normal")])

goku = CinMon("goku",     55, 18, 10, "normal",
    [Ataque("kamehameha", 22, "normal"),
     Ataque("instinto", 14, "normal", "buff"),
     Ataque("spirit bomb", 28, "normal")])

mclovin = CinMon("mclovin", 38, 11, 9, "normal",
    [Ataque("social", 12, "normal"),
     Ataque("awkward", 8, "normal")])

mewtwo = CinMon("mewtwo",  70, 24, 14, "normal",
    [Ataque("psiquico", 28, "normal"),
     Ataque("sombra", 20, "normal"),
     Ataque("aura", 15, "normal", "buff"),
     Ataque("destruicao", 35, "normal")])

rath = CinMon("rath",    50, 16, 11, "normal",
    [Ataque("golpe", 16, "normal"),
     Ataque("escudo", 8, "normal", "buff")])

# Lista completa (usada para clonar pelo nome)
cimons = [naruto, lupi, rayquaza, goku, mclovin, mewtwo, rath]