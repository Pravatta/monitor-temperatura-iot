# Monitor de Temperatura IoT

Sistema de monitoramento de temperatura em tempo real com sensor Tuya/SmartLife, servidor Flask local e extensão Chrome com alerta automático.

A ideia surgiu de uma necessidade simples: saber quando um ambiente ultrapassou a temperatura limite sem ter que ir até lá verificar. O sensor já existia (SmartLife/Tuya), o trabalho foi conectar os pontos e criar algo que avisasse automaticamente no navegador.

**Não tem dispositivo Tuya?** Sem problema. O modo demo roda com dados simulados (onda senoidal realista) sem nenhuma configuração extra.

---

## Como funciona

```
[Modo real]
Sensor Físico  -->  Tuya Cloud API  -->  Flask (servidor local)  -->  Extensão Chrome
                                               |
                                          SQLite (histórico)

[Modo demo]
Dados simulados  -->  Flask (servidor local)  -->  Extensão Chrome
```

O servidor Flask consulta a API da Tuya (ou gera dados simulados) a cada 10 segundos e armazena as leituras. A extensão Chrome busca os dados do servidor e exibe a temperatura no popup — ficando vermelha quando passa do threshold configurado.

---

## Componentes

**Servidor Flask (`server.py`)**
- Coleta temperatura em loop (real ou simulada)
- Armazena leituras no SQLite
- Expõe endpoints REST para a extensão consumir

**Extensão Chrome (`extension/`)**
- Popup com temperatura atual e indicador de alerta
- Atualiza automaticamente a cada 30 segundos
- Badge amarelo quando em modo demo
- Threshold configurável direto na interface

---

## Tecnologias

- Python 3.10+ / Flask
- Tuya Cloud API (REST com autenticação HMAC-SHA256)
- SQLite para histórico local
- Chrome Extension (Manifest V3) — JavaScript puro, sem dependências externas

---

## Instalação

```bash
git clone https://github.com/Pravatta/monitor-temperatura-iot.git
cd monitor-temperatura-iot
pip install -r requirements.txt
```

---

## Rodando em modo demo (sem sensor)

Por padrão o projeto já vem com `DEMO_MODE = True` em `config.py`. Basta iniciar o servidor:

```bash
python server.py
```

O terminal vai mostrar:
```
Modo:      DEMO (sem dispositivo real)
Servidor:  http://localhost:5050
Threshold: 28.0°C
Intervalo: 10s

[demo] 08:00:01  24.3°C
[demo] 08:00:11  25.1°C
[demo] 08:00:21  26.8°C  ** ALERTA **
```

---

## Configurando para uso real (Tuya)

Edite `config.py`:

```python
DEMO_MODE = False   # mude para False

TUYA_ACCESS_ID     = "seu_access_id"
TUYA_ACCESS_SECRET = "seu_access_secret"
TUYA_DEVICE_ID     = "id_do_sensor"
TUYA_REGION        = "br"     # "us", "eu", "br", "in", "cn"

THRESHOLD_CELSIUS  = 28.0
INTERVALO_COLETA   = 30       # segundos entre chamadas à API
```

Para obter as credenciais, crie um projeto gratuito em https://iot.tuya.com, vincule o dispositivo e gere um Access ID + Secret.

---

## Instalando a extensão no Chrome

1. Acesse `chrome://extensions/`
2. Ative o **Modo do desenvolvedor** (canto superior direito)
3. Clique em **Carregar sem compactação**
4. Selecione a pasta `extension/` do projeto

Com o servidor rodando, o popup já exibe a temperatura ao clicar na extensão.

---

## Endpoints da API

| Método | Rota | Descrição |
|---|---|---|
| GET | `/api/temperatura` | Leitura atual em JSON |
| GET | `/api/historico` | Últimas 24h de leituras |
| GET | `/api/status` | Status do servidor e configurações |

Exemplo de resposta do `/api/temperatura`:
```json
{
  "temperatura": 26.3,
  "unidade": "C",
  "alerta": false,
  "threshold": 28.0,
  "timestamp": "2026-04-27T14:32:00",
  "demo": true
}
```

---

## Estrutura

```
monitor-temperatura-iot/
├── server.py          # servidor Flask, loop de coleta e endpoints REST
├── tuya_client.py     # autenticação HMAC-SHA256 e chamadas na Tuya Cloud API
├── db.py              # gerenciamento do SQLite
├── config.py          # configurações — DEMO_MODE, credenciais, threshold
├── requirements.txt
├── .gitignore
└── extension/
    ├── manifest.json  # Manifest V3
    ├── popup.html     # interface do popup
    └── popup.js       # lógica: busca dados e atualiza o popup
```

---

## Iniciando com o Windows

Crie um arquivo `iniciar.bat` na pasta de inicialização (`shell:startup`):

```bat
@echo off
start /min pythonw C:\caminho\monitor-temperatura-iot\server.py
```

O servidor sobe junto com o Windows e o monitoramento fica sempre ativo em segundo plano.

---

## Segurança

Nunca suba `config.py` com credenciais reais. Em produção, use variáveis de ambiente ou um arquivo `.env` (já ignorado no `.gitignore`).

---

## Licença

MIT
