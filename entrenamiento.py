import csv
import json
import os

import numpy as np

from agentes import QLearning, Sarsa
from entorno import Entorno
from evaluacion import jugar_temporada

VALIDACION = range(100_000, 100_100)


def exportar_csv(ruta, filas):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=filas[0].keys())
        escritor.writeheader()
        escritor.writerows(filas)


def configuracion(agente):
    return {
        "algoritmo": agente.nombre, "alpha": agente.alpha, "gamma": agente.gamma,
        "epsilon_inicial": agente.epsilon, "epsilon_min": agente.epsilon_min,
        "decaimiento": agente.decaimiento, "semilla_agente": agente.semilla,
    }


def entrenar(agente, episodios=2000, progreso=None):
    config = configuracion(agente)
    historial = []
    for episodio in range(episodios):
        env = Entorno(semilla=episodio)       # semilla = índice del episodio
        epsilon = agente.epsilon
        agente.entrenar_episodio(env)
        agente.decaer()
        historial.append({
            **config, "episodio": episodio, "semilla_climatica": episodio,
            "epsilon": round(epsilon, 5), "dias": env.dias_ejecutados,
            "recompensa": env.recompensa_total, "crecimiento": env.crecimiento,
            "salud": env.salud, "agua": env.agua, "sobrevive": int(env.salud > 0),
        })
        if progreso and (episodio + 1) % 100 == 0:
            progreso(episodio + 1)
    return historial


def guardar(agente, nombre, config, episodios):
    os.makedirs("modelos", exist_ok=True)
    np.save(f"modelos/{nombre}.npy", agente.q)
    datos = {
        **config, "episodios": episodios,
        "esquema_estado": {
            "orden": ["fase", "humedad", "clima", "salud", "accion"],
            "forma": [3, 5, 4, 4, 4],
            "fase": ["1-30", "31-60", "61-90"],
            "humedad": ["0-29", "30-44", "45-75", "76-85", "86-100"],
            "clima": ["soleado", "nublado", "lluvia ligera", "lluvia fuerte"],
            "salud": ["1-24", "25-49", "50-69", "70-100"],
            "accion_mm": [0, 5, 10, 15],
        },
    }
    with open(f"modelos/{nombre}.json", "w", encoding="utf-8") as archivo:
        json.dump(datos, archivo, indent=2, ensure_ascii=False)


def cargar(nombre):
    with open(f"modelos/{nombre}.json", encoding="utf-8") as archivo:
        datos = json.load(archivo)
    clase = QLearning if datos["algoritmo"] == "Q-Learning" else Sarsa
    agente = clase()
    agente.q = np.load(f"modelos/{nombre}.npy")
    agente.epsilon = 0.0
    return agente


def validar(agente):
    filas = [jugar_temporada(agente, s) for s in VALIDACION]
    return {m: float(np.mean([f[m] for f in filas]))
            for m in ("recompensa", "crecimiento", "salud", "agua",
                      "sobrevive", "dias_optimos")}


if __name__ == "__main__":
    for nombre, agente in (("qlearning", QLearning()), ("sarsa", Sarsa())):
        config = configuracion(agente)
        print("Entrenando", agente.nombre)
        historial = entrenar(agente, 2000,
                             lambda n: print("  episodio", n))
        guardar(agente, nombre, config, 2000)
        exportar_csv(f"reportes/entrenamiento_{nombre}.csv", historial)
        print(validar(cargar(nombre)))