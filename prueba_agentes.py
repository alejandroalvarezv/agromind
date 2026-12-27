from agentes import QLearning, Sarsa

s, s2 = (0, 2, 0, 3), (0, 1, 1, 3)

for clase in (QLearning, Sarsa):
    agente = clase()
    agente.q[s][0] = 2
    agente.q[s2] = [2, 6, 4, 1]
    agente.actualizar(s, 0, 5, s2, 2)
    print(agente.nombre, round(float(agente.q[s][0]), 2))

    agente.q[s][0] = 2
    agente.actualizar(s, 0, -40, None)
    print("terminal", round(float(agente.q[s][0]), 2))