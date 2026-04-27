# Configurações do monitor de temperatura IoT
#
# DEMO_MODE = True  →  roda sem dispositivo real, gera temperaturas fictícias
#                       com variação senoidal + ruído aleatório. Ideal para
#                       testar a interface e o servidor localmente.
#
# DEMO_MODE = False →  conecta na Tuya IoT Cloud. Configure as credenciais
#                       abaixo e o ID do seu sensor de temperatura.
#                       Nunca suba este arquivo com credenciais reais — use .env.

DEMO_MODE = True   # mude para False quando tiver as credenciais da Tuya

# --- Credenciais Tuya (ignoradas em DEMO_MODE = True) ---
TUYA_ACCESS_ID     = "SEU_ACCESS_ID_AQUI"
TUYA_ACCESS_SECRET = "SEU_ACCESS_SECRET_AQUI"
TUYA_DEVICE_ID     = "ID_DO_SEU_SENSOR_AQUI"
TUYA_REGION        = "br"   # "us", "eu", "br", "in", "cn"

# --- Configurações gerais ---
THRESHOLD_CELSIUS  = 28.0   # alerta visual quando passar desse valor
PORTA_FLASK        = 5050
INTERVALO_COLETA   = 10     # segundos entre leituras (demo) ou entre chamadas à API
DB_PATH            = "leituras.db"
