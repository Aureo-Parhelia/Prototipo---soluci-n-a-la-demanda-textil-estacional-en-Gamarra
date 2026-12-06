import csv
import math
import os
import random


def generar_dataset_gamarra(ruta_csv: str = "gamarra_demanda_estacional.csv") -> str:
    random.seed(42)

    meses = [
        (1, "Enero", "Verano / Liquidación"),
        (2, "Febrero", "Campaña Escolar"),
        (3, "Marzo", "Campaña Escolar"),
        (4, "Abril", "Otoño / Transición"),
        (5, "Mayo", "Invierno / Abrigo"),
        (6, "Junio", "Invierno / Abrigo"),
        (7, "Julio", "Fiestas Patrias"),
        (8, "Agosto", "Primavera / Transición"),
        (9, "Setiembre", "Primavera / Transición"),
        (10, "Octubre", "Pre-Campaña Navideña"),
        (11, "Noviembre", "Campaña Navideña"),
        (12, "Diciembre", "Campaña Navideña"),
    ]

    prendas = [
        ("Polos algodón", 28.0, 14.5, 950),
        ("Casacas y buzos", 68.0, 36.0, 520),
        ("Pantalones y denim", 54.0, 29.0, 680),
        ("Camisas y blusas", 42.0, 21.5, 600),
    ]

    estacionalidad = {
        "Polos algodón": {
            1: 1.20, 2: 1.25, 3: 1.05, 4: 0.85, 5: 0.72, 6: 0.70,
            7: 1.15, 8: 0.90, 9: 1.00, 10: 1.15, 11: 1.35, 12: 1.55,
        },
        "Casacas y buzos": {
            1: 0.65, 2: 0.75, 3: 0.90, 4: 1.25, 5: 1.65, 6: 1.75,
            7: 1.20, 8: 0.95, 9: 0.80, 10: 0.75, 11: 0.80, 12: 0.85,
        },
        "Pantalones y denim": {
            1: 1.05, 2: 1.15, 3: 1.05, 4: 0.95, 5: 1.05, 6: 1.10,
            7: 1.25, 8: 0.95, 9: 1.00, 10: 1.15, 11: 1.35, 12: 1.50,
        },
        "Camisas y blusas": {
            1: 0.95, 2: 1.10, 3: 1.00, 4: 0.95, 5: 0.90, 6: 0.90,
            7: 1.20, 8: 0.95, 9: 1.05, 10: 1.15, 11: 1.30, 12: 1.45,
        },
    }

    filas = []
    for num_mes, nombre_mes, campana in meses:
        for prenda, precio_base, costo_base, base_demanda in prendas:
            factor = estacionalidad[prenda][num_mes]
            onda = 1.0 + 0.05 * math.sin(num_mes * 0.7)
            ruido = random.uniform(0.90, 1.10)
            demanda_unidades = max(120, int(round(base_demanda * factor * onda * ruido)))

            cobertura_simulada = random.uniform(0.75, 1.30)
            stock_disponible = max(100, int(round(demanda_unidades * cobertura_simulada)))

            precio_unit = round(precio_base * random.uniform(0.95, 1.06), 2)
            costo_unit = round(costo_base * random.uniform(0.95, 1.05), 2)

            filas.append({
                "mes_num": num_mes,
                "mes": nombre_mes,
                "campana": campana,
                "prenda": prenda,
                "unidades_vendidas": demanda_unidades,
                "stock_disponible": stock_disponible,
                "precio_unit_pen": precio_unit,
                "costo_unit_pen": costo_unit,
            })

    carpeta = os.path.dirname(ruta_csv)
    if carpeta:
        os.makedirs(carpeta, exist_ok=True)

    with open(ruta_csv, mode="w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)

    return ruta_csv


if __name__ == "__main__":
    generar_dataset_gamarra()