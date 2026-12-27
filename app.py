import os
import queue
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import numpy as np

from agentes import Aleatorio, RiegoFijo, Umbral, QLearning, Sarsa
from entorno import Entorno, fase
from entrenamiento import (configuracion, entrenar, exportar_csv,
                           guardar, cargar)
from experimentos import jugar_con_traza, METRICAS

os.chdir(os.path.dirname(os.path.abspath(__file__)))

CLIMAS = ["Soleado", "Nublado", "Lluvia ligera", "Lluvia fuerte"]
FASES = ["Temprana", "Media", "Tardía"]
ACCIONES = ["No regar", "Riego bajo", "Riego medio", "Riego alto"]
CLASES = {"Q-Learning": QLearning, "SARSA": Sarsa}


class App:
    def __init__(self, raiz):
        self.raiz = raiz
        raiz.title("AgroMind")
        self.agentes = {a.nombre: a for a in (Aleatorio(), RiegoFijo(), Umbral())}
        for nombre, archivo in (("Q-Learning", "qlearning"), ("SARSA", "sarsa")):
            if os.path.exists(f"modelos/{archivo}.npy"):
                self.agentes[nombre] = cargar(archivo)
        self.cola = queue.Queue()
        self.animacion = None

        pestanas = ttk.Notebook(raiz)
        pestanas.pack(fill="both", expand=True)
        self.tab_sim = ttk.Frame(pestanas, padding=10)
        self.tab_ent = ttk.Frame(pestanas, padding=10)
        self.tab_eva = ttk.Frame(pestanas, padding=10)
        pestanas.add(self.tab_sim, text="Simulación")
        pestanas.add(self.tab_ent, text="Entrenamiento")
        pestanas.add(self.tab_eva, text="Evaluación")

        self.crear_simulacion()
        self.crear_entrenamiento()
        self.crear_evaluacion()
        self.reiniciar()

    # ---------- Simulación ----------
    def crear_simulacion(self):
        barra = ttk.Frame(self.tab_sim)
        barra.pack(fill="x")
        ttk.Label(barra, text="Agente:").pack(side="left")
        self.combo = ttk.Combobox(barra, state="readonly", width=14,
                                  values=list(self.agentes))
        self.combo.set("Q-Learning" if "Q-Learning" in self.agentes else "Umbral")
        self.combo.pack(side="left", padx=5)
        self.combo.bind("<<ComboboxSelected>>", lambda e: self.reiniciar())
        ttk.Label(barra, text="Semilla:").pack(side="left")
        self.semilla = tk.StringVar(value="200000")
        ttk.Entry(barra, textvariable=self.semilla, width=10).pack(side="left", padx=5)
        for texto, comando in (("Iniciar / Reiniciar", self.reiniciar),
                               ("Siguiente día", self.siguiente),
                               ("Temporada completa", self.completa),
                               ("Cargar tabla Q", self.cargar_tabla),
                               ("Exportar traza", self.exportar_traza)):
            ttk.Button(barra, text=texto, command=comando).pack(side="left", padx=2)

        self.lienzo = tk.Canvas(self.tab_sim, width=800, height=300)
        self.lienzo.pack(pady=8)
        self.info = ttk.Label(self.tab_sim, font=("Consolas", 12), justify="left")
        self.info.pack(anchor="w")

    def detener(self):
        if self.animacion:
            self.raiz.after_cancel(self.animacion)
            self.animacion = None

    def reiniciar(self):
        self.detener()
        try:
            semilla = int(self.semilla.get())
        except ValueError:
            messagebox.showerror("Error", "La semilla debe ser un número entero.")
            return
        self.agente = self.agentes[self.combo.get()]
        self.agente.reiniciar(semilla)
        self.env = Entorno(semilla=semilla)
        self.traza = []
        self.accion = None
        self.ultima = 0.0
        self.actualizar()

    def siguiente(self):
        env = self.env
        if env.terminado:
            return
        dia = env.dia
        f, h, c, s = env.estado()
        self.accion = self.agente.actuar((f, h, c, s), env.humedad)
        self.ultima = env.paso(self.accion)
        self.traza.append({
            "agente": self.agente.nombre, "dia": dia, "fase": f,
            "nivel_humedad": h, "clima": CLIMAS[c], "nivel_salud": s,
            "accion": ACCIONES[self.accion], "humedad": env.humedad,
            "salud": env.salud, "crecimiento": env.crecimiento,
            "agua": env.agua, "recompensa": self.ultima,
            "terminado": int(env.terminado),
        })
        self.actualizar()

    def completa(self):
        self.detener()
        self.animar()

    def animar(self):
        self.siguiente()
        if not self.env.terminado:
            self.animacion = self.raiz.after(60, self.animar)
        else:
            self.animacion = None

    def actualizar(self):
        env = self.env
        clima = env.climas[env.dia - 1]
        if not env.terminado:
            condicion = "En curso"
        elif env.salud > 0:
            condicion = "Temporada completada: el cultivo sobrevivió"
        else:
            condicion = "El cultivo murió"
        accion = "-" if self.accion is None else \
            f"{ACCIONES[self.accion]} ({5 * self.accion} mm)"
        self.info.config(text=(
            f"Día: {env.dia}/90    Fase: {FASES[fase(env.dia)]}    "
            f"Clima: {CLIMAS[clima]}\n"
            f"Humedad: {env.humedad}%    Salud: {env.salud}%    "
            f"Crecimiento: {env.crecimiento:.1f}/180\n"
            f"Agua: {env.agua} mm    Última acción: {accion}\n"
            f"Recompensa: {self.ultima:+.1f}    "
            f"Acumulada: {env.recompensa_total:.1f}\n"
            f"Estado: {condicion}\n"
            "Vista de evaluación: sin exploración ni cambios en Q"))
        self.dibujar(clima)

    def dibujar(self, clima):
        env, c = self.env, self.lienzo
        c.delete("all")
        cielo = ["#8fd3ff", "#b7c4cf", "#9fb4c7", "#6f8399"][clima]
        c.create_rectangle(0, 0, 800, 190, fill=cielo, outline="")
        if clima == 0:
            c.create_rectangle(710, 25, 760, 75, fill="#ffd93b", outline="")
        else:
            for x in (90, 330, 590):
                c.create_rectangle(x, 30, x + 110, 60, fill="#eef2f5", outline="")
        if clima >= 2:
            for x in range(20, 800, 60 if clima == 2 else 30):
                for y in (80, 130):
                    c.create_line(x, y, x - 4, y + 14, fill="#1f6fd0", width=2)

        # El suelo se oscurece cuanto más húmedo está
        t = env.humedad / 100
        suelo = "#%02x%02x%02x" % (int(180 - 100 * t), int(130 - 75 * t),
                                   int(80 - 40 * t))
        c.create_rectangle(0, 190, 800, 300, fill=suelo, outline="")

        avance = env.crecimiento / 180
        if env.salud == 0:
            hoja = "#7a5a2f"
        elif env.salud < 50:
            hoja = "#c9b22e"
        else:
            hoja = "#3f9b35"
        for x in range(80, 800, 130):
            alto = 15 + 100 * avance
            c.create_rectangle(x - 4, 190 - alto, x + 4, 190, fill="#2f6b28",
                               outline="")
            for i in range(1 + int(3 * avance)):
                y = 190 - alto + i * 24
                c.create_rectangle(x - 22, y, x - 2, y + 14, fill=hoja, outline="")
                c.create_rectangle(x + 2, y + 6, x + 22, y + 20, fill=hoja,
                                   outline="")
            if avance > 0.15:
                r = 6 + 16 * avance
                c.create_oval(x - r, 235 - r / 2, x + r, 235 + r / 2,
                              fill="#e0b96a", outline="#8a6a30")

    def cargar_tabla(self):
        ruta = filedialog.askopenfilename(initialdir="modelos",
                                          filetypes=[("Tabla Q", "*.npy")])
        if not ruta:
            return
        try:
            nombre = os.path.splitext(os.path.basename(ruta))[0]
            agente = cargar(nombre)
        except Exception as error:
            messagebox.showerror("No se pudo cargar", str(error))
            return
        self.agentes[agente.nombre] = agente
        self.combo.config(values=list(self.agentes))
        self.combo.set(agente.nombre)
        self.reiniciar()

    def exportar_traza(self):
        if not self.traza:
            messagebox.showinfo("Traza", "Primero ejecuta al menos un día.")
            return
        exportar_csv("reportes/traza_app.csv", self.traza)
        messagebox.showinfo("Traza", "Guardada en reportes/traza_app.csv")

    # ---------- Entrenamiento ----------
    def crear_entrenamiento(self):
        self.campos = {}
        ttk.Label(self.tab_ent, text="Algoritmo").grid(row=0, column=0, sticky="w")
        self.algoritmo = ttk.Combobox(self.tab_ent, state="readonly",
                                      values=list(CLASES))
        self.algoritmo.set("Q-Learning")
        self.algoritmo.grid(row=0, column=1, pady=3)
        valores = (("alpha", 0.1), ("gamma", 0.95), ("epsilon", 1.0),
                   ("epsilon_min", 0.05), ("decaimiento", 0.995),
                   ("semilla", 42), ("episodios", 2000))
        for i, (nombre, valor) in enumerate(valores, start=1):
            ttk.Label(self.tab_ent, text=nombre).grid(row=i, column=0, sticky="w")
            var = tk.StringVar(value=str(valor))
            ttk.Entry(self.tab_ent, textvariable=var).grid(row=i, column=1, pady=3)
            self.campos[nombre] = var
        self.boton = ttk.Button(self.tab_ent, text="Entrenar", command=self.iniciar)
        self.boton.grid(row=9, column=0, columnspan=2, pady=10)
        self.progreso = ttk.Progressbar(self.tab_ent, length=400)
        self.progreso.grid(row=10, column=0, columnspan=2)
        self.estado_ent = ttk.Label(self.tab_ent, text="")
        self.estado_ent.grid(row=11, column=0, columnspan=2)

    def iniciar(self):
        try:
            p = {k: float(self.campos[k].get()) for k in
                 ("alpha", "gamma", "epsilon", "epsilon_min", "decaimiento")}
            p["semilla"] = int(self.campos["semilla"].get())
            episodios = int(self.campos["episodios"].get())
            if not (0 < p["alpha"] <= 1 and 0 <= p["gamma"] <= 1
                    and 0 <= p["epsilon_min"] <= p["epsilon"] <= 1
                    and 0 < p["decaimiento"] <= 1
                    and 1 <= episodios <= 100_000):
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Revisa los hiperparámetros.")
            return
        agente = CLASES[self.algoritmo.get()](**p)
        self.boton.config(state="disabled")
        self.progreso.config(maximum=episodios, value=0)
        self.estado_ent.config(text="Entrenando...")
        threading.Thread(target=self.trabajar, args=(agente, episodios),
                         daemon=True).start()
        self.revisar()

    def trabajar(self, agente, episodios):
        try:
            config = configuracion(agente)
            historial = entrenar(agente, episodios,
                                 lambda n: self.cola.put(("avance", n)))
            archivo = "app_qlearning" if agente.nombre == "Q-Learning" else "app_sarsa"
            guardar(agente, archivo, config, episodios)
            exportar_csv(f"reportes/entrenamiento_{archivo}.csv", historial)
            self.cola.put(("fin", agente))
        except Exception as error:
            self.cola.put(("error", error))

    def revisar(self):
        while not self.cola.empty():
            tipo, dato = self.cola.get()
            if tipo == "avance":
                self.progreso.config(value=dato)
                self.estado_ent.config(text=f"Episodio {dato}")
                continue
            self.boton.config(state="normal")
            if tipo == "fin":
                self.progreso.config(value=self.progreso["maximum"])
                self.agentes[dato.nombre] = dato
                self.combo.config(values=list(self.agentes))
                self.estado_ent.config(text="Listo. Modelo guardado en modelos/")
                self.reiniciar()
            else:
                self.estado_ent.config(text=f"Error: {dato}")
            return
        self.raiz.after(100, self.revisar)

    # ---------- Evaluación ----------
    def crear_evaluacion(self):
        ttk.Button(self.tab_eva,
                   text="Comparar agentes (100 temporadas de prueba)",
                   command=self.comparar).pack(pady=5)
        columnas = ("agente",) + METRICAS
        self.tabla = ttk.Treeview(self.tab_eva, columns=columnas,
                                  show="headings", height=6)
        for col in columnas:
            self.tabla.heading(col, text=col)
            self.tabla.column(col, width=110, anchor="center")
        self.tabla.pack(fill="x")
        ttk.Label(self.tab_eva,
                  text="sobrevive está en porcentaje. No se modifica ninguna tabla Q."
                  ).pack(pady=5)

    def comparar(self):
        self.detener()
        self.tabla.delete(*self.tabla.get_children())
        resumen, filas = [], []
        for agente in self.agentes.values():
            propias = [jugar_con_traza(agente, s, [])
                       for s in range(200_000, 200_100)]
            filas += propias
            prom = {m: float(np.mean([f[m] for f in propias])) for m in METRICAS}
            prom["sobrevive"] *= 100
            resumen.append({"agente": agente.nombre, **prom})
            self.tabla.insert("", "end", values=[agente.nombre] +
                              [f"{prom[m]:.2f}" for m in METRICAS])
        exportar_csv("reportes/comparacion_app.csv", resumen)
        exportar_csv("reportes/comparacion_app_temporadas.csv", filas)
        self.reiniciar()


if __name__ == "__main__":
    ventana = tk.Tk()
    App(ventana)
    ventana.mainloop()