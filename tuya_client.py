import time
import hmac
import hashlib
import requests
from config import TUYA_ACCESS_ID, TUYA_ACCESS_SECRET, TUYA_REGION

TUYA_BASE_URL = f"https://openapi.tuya{TUYA_REGION}.com"


class TuyaClient:
    def __init__(self):
        self._token     = None
        self._token_exp = 0

    def _assinar(self, timestamp: str, payload: str) -> str:
        mensagem = TUYA_ACCESS_ID + timestamp + payload
        return hmac.new(
            TUYA_ACCESS_SECRET.encode(),
            mensagem.encode(),
            hashlib.sha256
        ).hexdigest().upper()

    def _obter_token(self):
        if self._token and time.time() < self._token_exp:
            return self._token

        timestamp = str(int(time.time() * 1000))
        assinatura = self._assinar(timestamp, "")

        resp = requests.get(
            f"{TUYA_BASE_URL}/v1.0/token?grant_type=1",
            headers={
                "client_id":  TUYA_ACCESS_ID,
                "sign":       assinatura,
                "t":          timestamp,
                "sign_method":"HMAC-SHA256",
            }
        )
        dados = resp.json()
        if not dados.get("success"):
            raise RuntimeError(f"Erro ao obter token Tuya: {dados.get('msg')}")

        self._token     = dados["result"]["access_token"]
        self._token_exp = time.time() + dados["result"]["expire_time"] - 60
        return self._token

    def get_temperatura(self, device_id: str) -> float | None:
        token     = self._obter_token()
        timestamp = str(int(time.time() * 1000))
        assinatura = self._assinar(timestamp, token)

        resp = requests.get(
            f"{TUYA_BASE_URL}/v1.0/devices/{device_id}/status",
            headers={
                "client_id":   TUYA_ACCESS_ID,
                "access_token":token,
                "sign":        assinatura,
                "t":           timestamp,
                "sign_method": "HMAC-SHA256",
            }
        )
        dados = resp.json()
        if not dados.get("success"):
            return None

        for item in dados.get("result", []):
            if item["code"] in ("temp_current", "va_temperature"):
                # Tuya retorna temperatura * 10 em alguns sensores
                valor = item["value"]
                return valor / 10 if valor > 100 else float(valor)

        return None
