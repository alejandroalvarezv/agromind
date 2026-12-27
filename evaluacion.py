from entorno import Entorno
from agentes import Aleatorio, RiegoFijo, Umbral


def jugar_temporada(agente, semilla):
    env = Entorno(semilla=semilla)
    agente.reiniciar(semilla)
    while not env.terminado:
        env.paso(agente.actuar(env.estado(), env.humedad))
    return {
        "agente": agente.nombre,
        "semilla": semilla,
        "recompensa": env.recompensa_total,
        "crecimiento": env.crecimiento,
        "salud": env.salud,
        "agua": env.agua,
        "sobrevive": int(env.salud > 0),
        "dias_optimos": env.dias_optimos,
        "dias": env.dias_ejecutados,
    }


if __name__ == "__main__":
    for agente in (Aleatorio(), RiegoFijo(), Umbral()):
        print(jugar_temporada(agente, 100_000))