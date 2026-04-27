const SERVIDOR = "http://localhost:5050";

async function atualizar() {
  try {
    const resp = await fetch(`${SERVIDOR}/api/temperatura`);
    const dados = await resp.json();

    const tempEl   = document.getElementById("temp");
    const statusEl = document.getElementById("status");
    const horaEl   = document.getElementById("hora");
    const limiteEl = document.getElementById("limite");

    const temp = dados.temperatura.toFixed(1);
    tempEl.textContent = `${temp}°C`;

    if (dados.alerta) {
      tempEl.className   = "temperatura alerta";
      statusEl.className = "status alerta";
      statusEl.textContent = "ACIMA DO LIMITE";
    } else {
      tempEl.className   = "temperatura normal";
      statusEl.className = "status normal";
      statusEl.textContent = "Normal";
    }

    limiteEl.textContent = `${dados.threshold}°C`;

    const demoEl = document.getElementById("demo-badge");
    if (demoEl) demoEl.style.display = dados.demo ? "block" : "none";

    const ts  = new Date(dados.timestamp);
    horaEl.textContent = ts.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" });

  } catch {
    document.getElementById("status").textContent = "Servidor offline";
    document.getElementById("status").className   = "status alerta";
  }
}

function salvarConfig() {
  const val = parseFloat(document.getElementById("threshold").value);
  if (isNaN(val)) return;
  // Em produção: enviar para o servidor via PUT /api/config
  // Por enquanto salva só localmente no popup
  document.getElementById("limite").textContent = `${val}°C`;
}

atualizar();
setInterval(atualizar, 30000);
