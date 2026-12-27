import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from agentes import Aleatorio, RiegoFijo, Umbral, QLearning, Sarsa
from entorno import Entorno
from entrenamiento import (configuracion, entrenar, exportar_csv,
                           guardar, validar)

PRUEBA = range(200_000, 200_100)
EPISODIOS = 2000
CONFIGS = {
    "inicial": {},
    "alpha_0.2": {"alpha": 0.2},
    "decaimiento_0.998": {"decaimiento": 0.998},
}
METRICAS = ("recompensa", "crecimiento", "salud", "agua",
            "sobrevive", "dias_optimos")


def jugar_con_traza(agente, semilla, traza):
    env = Entorno(semilla=semilla)
    agente.reiniciar(semilla)
    while not env.terminado:
        dia = env.dia
        f, h, c, s = env.estado()
        accion = agente.actuar((f, h, c, s), env.humedad)
        r = env.paso(accion)
        traza.append({
            "agente": agente.nombre, "semilla": semilla, "dia": dia,
            "fase": f, "nivel_humedad": h, "clima": c, "nivel_salud": s,
            "accion": accion, "riego_mm": 5 * accion,
            "humedad": env.humedad, "salud": env.salud,
            "crecimiento": env.crecimiento, "agua": env.agua,
            "recompensa": r, "recompensa_acumulada": env.recompensa_total,
            "terminado": int(env.terminado),
        })
    return {
        "agente": agente.nombre, "semilla": semilla,
        "recompensa": env.recompensa_total, "crecimiento": env.crecimiento,
        "salud": env.salud, "agua": env.agua,
        "sobrevive": int(env.salud > 0),
        "dias_optimos": env.dias_optimos, "dias": env.dias_ejecutados,
    }


def main():
    os.makedirs("reportes", exist_ok=True)
    experimentos, elegidos, curvas = [], [], {}

    # 1. Entrenar 3 configuraciones y elegir con validación
    for archivo, clase in (("qlearning", QLearning), ("sarsa", Sarsa)):
        mejor = None
        for nombre, cambios in CONFIGS.items():
            agente = clase(**cambios)
            config = configuracion(agente)
            print("Entrenando", agente.nombre, nombre)
            historial = entrenar(agente, EPISODIOS)
            exportar_csv(f"reportes/entrenamiento_{archivo}_{nombre}.csv",
                         historial)
            res = validar(agente)
            experimentos.append({**config, "configuracion": nombre, **res})
            if mejor is None or res["recompensa"] > mejor[0]:
                mejor = (res["recompensa"], nombre, agente, config, historial)
        _, nombre, agente, config, historial = mejor
        print("Elegida para", agente.nombre, ":", nombre)
        guardar(agente, archivo, config, EPISODIOS)
        elegidos.append(agente)
        curvas[agente.nombre] = [fila["recompensa"] for fila in historial]
    exportar_csv("reportes/experimentos_validacion.csv", experimentos)

    # 2. Prueba final: cinco agentes, mismas temporadas, sin aprender
    filas, traza, resumen = [], [], []
    for agente in [Aleatorio(), RiegoFijo(), Umbral()] + elegidos:
        propias = [jugar_con_traza(agente, s, traza) for s in PRUEBA]
        filas += propias
        prom = {m: float(np.mean([f[m] for f in propias])) for m in METRICAS}
        prom["sobrevive"] *= 100
        resumen.append({"agente": agente.nombre, **prom})
        print(agente.nombre, {m: round(v, 2) for m, v in prom.items()})
    exportar_csv("reportes/prueba_por_temporada.csv", filas)
    exportar_csv("reportes/prueba_resumen.csv", resumen)
    exportar_csv("reportes/trazabilidad_diaria.csv", traza)

    # 3. Gráficas
    plt.figure(figsize=(9, 5))
    for nombre, valores in curvas.items():
        media = np.convolve(valores, np.ones(100) / 100, mode="valid")
        plt.plot(range(100, len(valores) + 1), media, label=nombre)
    plt.xlabel("Episodio")
    plt.ylabel("Recompensa (media móvil de 100)")
    plt.title("Curvas de entrenamiento")
    plt.legend()
    plt.tight_layout()
    plt.savefig("reportes/curvas_entrenamiento.png", dpi=150)
    plt.close()

    plt.figure(figsize=(10, 5))
    etiquetas = [f'{e["algoritmo"]}\n{e["configuracion"]}' for e in experimentos]
    plt.bar(etiquetas, [e["recompensa"] for e in experimentos])
    plt.ylabel("Recompensa promedio en validación")
    plt.title("Experimentos")
    plt.xticks(fontsize=8)
    plt.tight_layout()
    plt.savefig("reportes/experimentos.png", dpi=150)
    plt.close()

    figura, ejes = plt.subplots(2, 3, figsize=(13, 7))
    nombres = [r["agente"] for r in resumen]
    for eje, m in zip(ejes.flat, METRICAS):
        eje.bar(nombres, [r[m] for r in resumen])
        eje.set_title(m + (" (%)" if m == "sobrevive" else ""))
        eje.tick_params(axis="x", rotation=30, labelsize=8)
    figura.suptitle("Prueba final (100 temporadas)")
    figura.tight_layout()
    figura.savefig("reportes/comparacion_final.png", dpi=150)
    plt.close(figura)


if __name__ == "__main__":
    main()