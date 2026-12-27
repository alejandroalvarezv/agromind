from entorno import Entorno

env = Entorno(climas=[0, 1, 2] + [0] * 87)
for accion in (0, 2, 0):
    r = env.paso(accion)
    print(env.humedad, env.salud, env.crecimiento, env.agua, r, env.recompensa_total)
print(env.estado())