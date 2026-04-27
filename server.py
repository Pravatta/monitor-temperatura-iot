import math
import random
import time
import threading
from datetime import datetime
from flask import Flask, jsonify
from flask_cors import CORS
from db import salvar_leitura, buscar_historico
from config import (
    DEMO_MODE, PORTA_FLASK, INTERVALO_COLETA,
    THRESHOLD_CELSIUS, TUYA_DEVICE_ID,
)

app   = Flask(__name__)
CORS(app)
cache = {"temperatura": None, "alerta": False, "timestamp": None}

_demo_start = time.time()


def _temperatura_demo() -> float:
    """
    Simula um sensor real: oscilação senoidal com período de 2 horas
    + ruído gaussiano de ±0.5°C. Temperatura base de 24°C, pico em 30°C.
    Assim a extensão exibe alerta intermitente durante a demonstração.
    """
    elapsed   = time.time() - _demo_start
    period    = 7200          # 2 horas em segundos
    base      = 24.0
    amplitude = 6.0
    noise     = random.gauss(0, 0.3)
    temp      = base + amplitude * math.sin(2 * math.pi * elapsed / period) + noise
    return round(temp, 1)


def loop_coleta():
    if DEMO_MODE:
        print("[demo] Modo demo ativo — gerando temperaturas simuladas")

    while True:
        try:
            if DEMO_MODE:
                temp = _temperatura_demo()
            else:
                from tuya_client import TuyaClient
                tuya = TuyaClient()
                temp = tuya.get_temperatura(TUYA_DEVICE_ID)

            if temp is not None:
                alerta    = temp >= THRESHOLD_CELSIUS
                timestamp = datetime.now().isoformat()
                cache.update({"temperatura": temp, "alerta": alerta, "timestamp": timestamp})
                salvar_leitura(temp, alerta, timestamp)

                modo = "[demo]" if DEMO_MODE else "[real]"
                alr  = " ** ALERTA **" if alerta else ""
                print(f"{modo} [{datetime.now().strftime('%H:%M:%S')}] {temp}°C{alr}")

        except Exception as e:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Erro na coleta: {e}")

        time.sleep(INTERVALO_COLETA)


@app.route("/api/temperatura")
def temperatura_atual():
    if cache["temperatura"] is None:
        return jsonify({"erro": "Nenhuma leitura disponível ainda. Aguarde alguns segundos."}), 503
    return jsonify({
        "temperatura": cache["temperatura"],
        "unidade":     "C",
        "alerta":      cache["alerta"],
        "threshold":   THRESHOLD_CELSIUS,
        "timestamp":   cache["timestamp"],
        "demo":        DEMO_MODE,
    })


@app.route("/api/historico")
def historico():
    dados = buscar_historico(horas=24)
    return jsonify(dados)


@app.route("/api/status")
def status():
    return jsonify({
        "online":           True,
        "demo_mode":        DEMO_MODE,
        "ultima_leitura":   cache["timestamp"],
        "intervalo_coleta": INTERVALO_COLETA,
        "threshold":        THRESHOLD_CELSIUS,
    })


if __name__ == "__main__":
    modo_str = "DEMO (sem dispositivo real)" if DEMO_MODE else "PRODUÇÃO (Tuya IoT Cloud)"
    print(f"Modo:      {modo_str}")
    print(f"Servidor:  http://localhost:{PORTA_FLASK}")
    print(f"Threshold: {THRESHOLD_CELSIUS}°C")
    print(f"Intervalo: {INTERVALO_COLETA}s\n")

    thread = threading.Thread(target=loop_coleta, daemon=True)
    thread.start()

    app.run(host="0.0.0.0", port=PORTA_FLASK, debug=False)
