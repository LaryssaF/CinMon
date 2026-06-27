# core/config.py
# Todas as constantes do jogo em um único lugar.

LARGURA  = 1024
ALTURA   = 512
FPS      = 60

PLAYER_W = 64
PLAYER_H = 64
VEL      = 16   # pixels por passo

# Posição inicial do jogador (cenário 4 – lab do Iyoda)
POS_INICIAL = (576, 64)

# Cores
BRANCO   = (255, 255, 255)
PRETO    = (0,   0,   0)
VERDE    = (72,  200, 72)
AMARELO  = (255, 220, 0)
VERMELHO = (200, 40,  40)
AZUL_ESC = (20,  40,  100)
CINZA    = (60,  60,  60)
CINZA_CL = (180, 180, 180)
PRETO_T  = (0,   0,   0,  160)   # transparente

# HUD
HUD_BARRA_W = 150
HUD_BARRA_H = 10
HUD_XP_W    = 270