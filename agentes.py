import random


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