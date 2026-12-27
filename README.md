# AgroMind

Sistema de optimización de riego para un cultivo de papa mediante aprendizaje por refuerzo tabular (Q-Learning y SARSA), implementados manualmente.

## Requisitos

- Windows con Python 3.12 oficial (incluye Tkinter)
- NumPy y Matplotlib (ver `requirements.txt`)

## Instalación

```powershell
git clone https://github.com/alejandroalvarezv/agromind.git
cd agromind
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Ejecución

| Comando | Qué hace |
|---|---|
| `python app.py` | Abre la interfaz gráfica |
| `python prueba_entorno.py` | Verifica el ejemplo de tres días del enunciado |
| `python prueba_agentes.py` | Verifica las ecuaciones de Q-Learning y SARSA |
| `python evaluacion.py` | Juega una temporada con las estrategias de referencia |
| `python entrenamiento.py` | Entrena ambos agentes con la configuración inicial |
| `python experimentos.py` | Entrena 3 configuraciones por algoritmo, elige con validación y ejecuta la prueba final |

`entrenamiento.py` y `experimentos.py` sobrescriben las tablas de `modelos/`. Para dejar las mejores, ejecute `experimentos.py` al final.

## Uso de la interfaz

- **Simulación:** elegir agente y semilla, avanzar un día o la temporada completa, cargar una tabla Q y exportar la traza.
- **Entrenamiento:** configurar hiperparámetros y entrenar. Se guarda como `app_qlearning` o `app_sarsa`.
- **Evaluación:** compara los agentes en las mismas 100 temporadas, sin modificar las tablas Q.

## Estructura

| Archivo o carpeta | Contenido |
|---|---|
| `entorno.py` | Clima, humedad, salud, crecimiento, recompensa y estados |
| `agentes.py` | Aleatorio, Riego fijo, Umbral, Q-Learning y SARSA |
| `entrenamiento.py` | Entrenamiento, guardado, carga y validación |
| `experimentos.py` | Experimentos, prueba final, reportes y gráficas |
| `app.py` | Interfaz gráfica (Tkinter) |
| `modelos/` | Tablas Q (`.npy`) con configuración y esquema de estados (`.json`) |
| `reportes/` | Reportes CSV y gráficas |

## Modelo

- **Episodio:** 90 días o hasta que la salud llegue a 0.
- **Estado:** fase (3), humedad (5), clima (4) y salud (4) = 240 estados.
- **Acciones:** regar 0, 5, 10 o 15 mm.
- **Semillas:** entrenamiento 0 en adelante, validación 100000–100099, prueba 200000–200099.

## Resultados (prueba final, 100 temporadas)

| Agente | Recompensa | Crecimiento | Agua (mm) | Supervivencia |
|---|---|---|---|---|
| Aleatorio | -185.47 | 22.83 | 249.45 | 0% |
| Riego fijo | -18.47 | 72.65 | 319.95 | 28% |
| Umbral | 378.30 | 143.32 | 361.90 | 100% |
| Q-Learning (configuración inicial) | 473.29 | 172.24 | 370.05 | 100% |
| SARSA (alpha = 0.2) | 477.77 | 173.56 | 371.35 | 100% |
