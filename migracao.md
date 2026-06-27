# CinMon — Guia de Migração e Arquitetura Refatorada

## O que foi mudado e por quê

### Problema 1 — Texto renderizado como colagem de imagens de letras
**Antes:** cada letra era um arquivo PNG carregado em `imagens.py` (26 arquivos),
e funções como `rodarpalavra()` e `nomecin1()` percorriam listas de surfaces
para "escrever" texto na tela — resultando em alinhamento quebrado e código gigante.

**Depois:** `ui/hud.py` usa `pygame.font.SysFont('monospace', ...)`.
Uma única chamada `texto(surface, msg, x, y)` imprime qualquer string.
O sistema de fontes é inicializado uma vez em `inicializar_hud()`.

---

### Problema 2 — `time.sleep()` travava o loop inteiro
**Antes:** mensagens eram exibidas com `time.sleep(1.5)` após cada frase,
congelando pygame (sem processar eventos, sem atualizar a tela).

**Depois:** `ui/dialogo.py` → classe `GerenciadorDialogo`.
- Exibe o texto caractere a caractere ("typewriter") dentro do loop normal.
- O jogador avança com **Espaço** — sem bloqueio de nenhum tipo.
- Fila de mensagens: `dialogo.falar_varias([...])`.

---

### Problema 3 — Estrutura de arquivos plana e dependências circulares
**Antes:** `jogo.py` → `funcoes_Classes.py` → `imagens.py` → `objetos.py`
→ `variaveis.py` → `imagens.py` (circular). Um único `funcoes_Classes.py`
com **2 817 linhas** misturando classes, funções de batalha, funções de UI,
funções de cenário e lógica de rede.

**Depois — estrutura de pastas:**
```
cinmon/
├── main.py              ← loop principal limpo (~120 linhas)
├── core/
│   └── config.py        ← todas as constantes (cores, dimensões, FPS)
├── entities/
│   ├── player.py        ← classe Player (movimento + colisão)
│   └── item.py          ← ItemMapa + Inventario + verificar_coleta()
├── ui/
│   ├── hud.py           ← texto, barras HP/XP, menus, notificações
│   └── dialogo.py       ← diálogo typewriter não-bloqueante
└── scenes/
    ├── gerenciador.py   ← padrão State (GerenciadorCenas)
    └── exploracao.py    ← cena de exploração (movimento + coleta + HUD)
```

---

### Problema 4 — Estado global em `variaveis.py`
**Antes:** `variaveis.posx`, `variaveis.listatual`, `variaveis.gramasatual`
eram modificados por qualquer módulo, tornando o rastreamento de bugs difícil.

**Depois:** o estado do player vive dentro de `Player.x / Player.y`.
O estado da cena vive em `CenaExploracao`. Não há variáveis globais mutáveis.

---

## Requisitos mínimos — como foram implementados

| Requisito | Implementação |
|---|---|
| **Personagem se movimenta** | `Player.mover(direcao, objetos_colisao)` com detecção de limites e colisão |
| **Interagir / coletar item** | `Espaço` → `CenaExploracao._tentar_interagir()` → `verificar_coleta()` |
| **Exibir quantidade coletada** | `Inventario.quantidade(nome)` → `mostrar_contador_item()` no HUD, atualizado a cada frame |

---

## Como rodar

```bash
# Dentro da pasta cinmon/
python main.py
```

**Teclas:**
| Tecla | Ação |
|---|---|
| ← ↑ → ↓ | Mover o personagem |
| Espaço | Interagir / coletar item / avançar diálogo |
| S | Salvar posição e inventário |

---

## Como integrar o código legado gradualmente

O `main.py` já tenta importar `imagens` do projeto original com fallback
para placeholders coloridos — você pode rodar sem os assets para testar,
e os sprites reais aparecem automaticamente quando colocados na pasta correta.

Para integrar as batalhas e outros sistemas do jogo original:

1. Mova as classes `Cimons`, `equipe`, `mochila`, `ataques` de
   `funcoes_Classes.py` → `entities/cinmon.py` e `entities/equipe.py`.
2. Crie `scenes/batalha.py` que herda de `Cena` e recebe um `GerenciadorDialogo`
   — substitua todos os `time.sleep()` por `dialogo.falar()`.
3. Substitua `nomecin1()` / `nomecin2()` por `ui.hud.info_cinmon_aliado()` /
   `ui.hud.info_cinmon_inimigo()`.
4. Remova `funcoes_Classes.py` linha a linha à medida que cada função for
   migrada para o módulo correto.