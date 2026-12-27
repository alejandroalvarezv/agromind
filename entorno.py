import random

DIAS = 90
PESOS_CLIMA = (45, 30, 15, 10)   # soleado, nublado, ligera, fuerte
LLUVIA = (0, 0, 5, 10)
PERDIDA = (8, 5, 3, 2)


def clip(x):
    return max(0, min(100, x))


def generar_climas(semilla):
    return random.Random(semilla).choices((0, 1, 2, 3), weights=PESOS_CLIMA, k=DIAS)


def cambio_salud(h):
    if 45 <= h <= 75:
        return 3
    if 30 <= h <= 44 or 76 <= h <= 85:
        return 1
    if 20 <= h <= 29 or 86 <= h <= 95:
        return -3
    return -6


def incremento_crecimiento(h, s):
    if s == 0:                       
        return 0.0
    if 45 <= h <= 75 and s >= 70:
        return 2.0
    if 30 <= h <= 85 and s >= 40:
        return 1.0
    return 0.2


def recompensa_diaria(h, s_antes, s_nueva, riego):
    if 45 <= h <= 75:
        r_humedad = 5
    elif 30 <= h <= 44 or 76 <= h <= 85:
        r_humedad = 2
    elif 20 <= h <= 29 or 86 <= h <= 95:
        r_humedad = -3
    else:
        r_humedad = -8
    if s_nueva > s_antes:
        r_salud = 2
    elif s_nueva < s_antes:
        r_salud = -2
    else:
        r_salud = 0
    return r_humedad + r_salud - riego / 5


def fase(dia):
    return 0 if dia <= 30 else (1 if dia <= 60 else 2)


def nivel_humedad(h):
    if h <= 29: return 0
    if h <= 44: return 1
    if h <= 75: return 2
    if h <= 85: return 3
    return 4


def nivel_salud(s):
    if s <= 24: return 0
    if s <= 49: return 1
    if s <= 69: return 2
    return 3


class Entorno:
    def __init__(self, semilla=0, climas=None):
        self.climas = climas if climas is not None else generar_climas(semilla)
        self.dia = 1
        self.humedad = 50
        self.salud = 80
        self.crecimiento = 0.0
        self.agua = 0
        self.recompensa_total = 0.0
        self.dias_optimos = 0
        self.dias_ejecutados = 0
        self.terminado = False

    def estado(self):
        """(fase, nivel de humedad, clima, nivel de salud)"""
        if self.terminado:
            return None
        return (fase(self.dia), nivel_humedad(self.humedad),
                self.climas[self.dia - 1], nivel_salud(self.salud))

    def paso(self, accion):
        """Simula un día. accion: 0, 1, 2 o 3."""
        if self.terminado:
            raise RuntimeError("El episodio ya terminó")
        clima = self.climas[self.dia - 1]
        riego = 5 * accion
        salud_antes = self.salud

        self.humedad = clip(self.humedad + riego + LLUVIA[clima] - PERDIDA[clima])
        self.salud = clip(self.salud + cambio_salud(self.humedad))
        self.crecimiento = round(
            self.crecimiento + incremento_crecimiento(self.humedad, self.salud), 1)
        self.agua += riego
        recompensa = recompensa_diaria(self.humedad, salud_antes, self.salud, riego)

        if self.salud == 0:                  
            recompensa += -30
            self.terminado = True
        elif self.dia == DIAS:               
            recompensa += 20 + 0.5 * self.crecimiento
            self.terminado = True

        self.recompensa_total += recompensa
        self.dias_ejecutados += 1
        if 45 <= self.humedad <= 75:
            self.dias_optimos += 1
        if not self.terminado:
            self.dia += 1
        return recompensa