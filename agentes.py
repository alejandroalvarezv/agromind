import random
import numpy as np


class Aleatorio:
    nombre = "Aleatorio"

    def reiniciar(self, semilla):

        self.rng = random.Random(semilla + 300_000)

    def actuar(self, estado, humedad):
        return self.rng.randrange(4)


class RiegoFijo:
    nombre = "Riego fijo"

    def reiniciar(self, semilla):
        pass

    def actuar(self, estado, humedad):
        return 1                     


class Umbral:
    nombre = "Umbral"

    def reiniciar(self, semilla):
        pass

    def actuar(self, estado, humedad):
        return 2 if humedad < 45 else 0


class AgenteQ:
    def __init__(self, alpha=0.1, gamma=0.95, epsilon=1.0, 
                epsilon_min=0.05, decaimiento=0.995, semilla=42):
        self.semilla = semilla
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.decaimiento = decaimiento
        self.rng = random.Random(semilla)    
        self.q = np.zeros((3, 5, 4, 4, 4))     

    def elegir(self, estado):
        """Entrenamiento: política epsilon-greedy."""
        if self.rng.random() < self.epsilon:
            return self.rng.randrange(4)                  
        valores = self.q[estado]
        mejores = np.flatnonzero(valores == valores.max())
        return int(self.rng.choice(mejores))               

    def actuar(self, estado, humedad=None):
        """Evaluación: sin explorar; empate = menor código."""
        return int(np.argmax(self.q[estado]))

    def reiniciar(self, semilla):
        pass

    def decaer(self):
        self.epsilon = max(self.epsilon_min, self.epsilon * self.decaimiento)


class QLearning(AgenteQ):
    nombre = "Q-Learning"

    def actualizar(self, s, a, r, s2, a2=None):
        objetivo = r
        if s2 is not None:                    
            objetivo += self.gamma * self.q[s2].max()
        self.q[s][a] += self.alpha * (objetivo - self.q[s][a])

    def entrenar_episodio(self, env):
        s = env.estado()
        while not env.terminado:
            a = self.elegir(s)
            r = env.paso(a)
            s2 = env.estado()
            self.actualizar(s, a, r, s2)
            s = s2


class Sarsa(AgenteQ):
    nombre = "SARSA"

    def actualizar(self, s, a, r, s2, a2=None):
        objetivo = r
        if s2 is not None:
            objetivo += self.gamma * self.q[s2][a2]
        self.q[s][a] += self.alpha * (objetivo - self.q[s][a])

    def entrenar_episodio(self, env):
        s = env.estado()
        a = self.elegir(s)
        while not env.terminado:
            r = env.paso(a)
            s2 = env.estado()
            a2 = None if s2 is None else self.elegir(s2)
            self.actualizar(s, a, r, s2, a2)
            s, a = s2, a2      