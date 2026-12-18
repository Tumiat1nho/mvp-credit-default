// URL da API: mesma origem quando servido pelo back-end; localhost quando aberto como arquivo
const API_URL = window.location.protocol.startsWith("http")
  ? window.location.origin
  : "http://127.0.0.1:8000";

const MESES = ["Set", "Ago", "Jul", "Jun", "Mai", "Abr"];

const OPCOES_PAGAMENTO = [
  [-2, "Sem consumo"],
  [-1, "Pago em dia"],
  [0, "Rotativo"],
  ...Array.from({ length: 8 }, (_, i) => [i + 1, `Atraso ${i + 1} ${i === 0 ? "mês" : "meses"}`]),
];

const EXEMPLOS = {
  adimplente: {
    LIMIT_BAL: 300000, EDUCATION: 1, AGE: 40,
    PAY: [-1, -1, -1, -1, -1, -1],
    BILL_AMT: [15000, 12000, 14000, 11000, 13000, 10000],
    PAY_AMT: [12000, 14000, 11000, 13000, 10000, 9000],
  },
  inadimplente: {
    LIMIT_BAL: 30000, EDUCATION: 3, AGE: 25,
    PAY: [2, 2, 2, 0, 0, 0],
    BILL_AMT: [29000, 28500, 27000, 26000, 25000, 24000],
    PAY_AMT: [0, 1000, 0, 1000, 1000, 1000],
  },
};

const form = document.getElementById("form-cliente");
const resultado = document.getElementById("resultado");

// Monta os 18 campos mensais (situação, fatura e pagamento)
function criarCamposMensais() {
  MESES.forEach((mes, i) => {
    const n = i + 1;
    const opcoes = OPCOES_PAGAMENTO
      .map(([valor, texto]) => `<option value="${valor}"${valor === -1 ? " selected" : ""}>${texto}</option>`)
      .join("");
    document.getElementById("grupo-pay").insertAdjacentHTML(
      "beforeend",
      `<label>${mes}<select name="PAY_${n}" required>${opcoes}</select></label>`
    );
    document.getElementById("grupo-bill").insertAdjacentHTML(
      "beforeend",
      `<label>${mes}<input type="number" name="BILL_AMT${n}" min="-1000000" max="10000000" required></label>`
    );
    document.getElementById("grupo-payamt").insertAdjacentHTML(
      "beforeend",
      `<label>${mes}<input type="number" name="PAY_AMT${n}" min="0" max="10000000" required></label>`
    );
  });
}

function preencherExemplo(nome) {
  const ex = EXEMPLOS[nome];
  form.LIMIT_BAL.value = ex.LIMIT_BAL;
  form.EDUCATION.value = ex.EDUCATION;
  form.AGE.value = ex.AGE;
  for (let n = 1; n <= 6; n++) {
    form[`PAY_${n}`].value = ex.PAY[n - 1];
    form[`BILL_AMT${n}`].value = ex.BILL_AMT[n - 1];
    form[`PAY_AMT${n}`].value = ex.PAY_AMT[n - 1];
  }
  esconderResultado();
}

function lerFormulario() {
  const dados = {};
  for (const [campo, valor] of new FormData(form)) {
    dados[campo] = Number(valor);
  }
  return dados;
}

function mostrarResultado(classe, titulo, texto) {
  resultado.className = `resultado ${classe}`;
  resultado.innerHTML = "";
  const h2 = document.createElement("h2");
  h2.textContent = titulo;
  const p = document.createElement("p");
  p.textContent = texto;
  resultado.append(h2, p);
}

function esconderResultado() {
  resultado.className = "resultado oculto";
}

async function prever(evento) {
  evento.preventDefault();
  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const botao = document.getElementById("btn-prever");
  botao.disabled = true;
  botao.textContent = "Calculando...";

  try {
    const resposta = await fetch(`${API_URL}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(lerFormulario()),
    });
    const corpo = await resposta.json();

    if (!resposta.ok) {
      mostrarResultado("erro", "Dados inválidos", "Revise os campos: algum valor está fora da faixa aceita.");
      return;
    }

    if (corpo.classe === 1) {
      mostrarResultado("risco", "Inadimplente",
        "O modelo prevê que este cliente NÃO pagará a próxima fatura. Recomenda-se análise do caso.");
    } else {
      mostrarResultado("ok", "Adimplente",
        "O modelo prevê que este cliente pagará a próxima fatura.");
    }
  } catch (erro) {
    mostrarResultado("erro", "Erro de conexão", "Não foi possível falar com a API. Verifique se o back-end está rodando.");
  } finally {
    botao.disabled = false;
    botao.textContent = "Prever";
  }
}

criarCamposMensais();
form.addEventListener("submit", prever);
form.addEventListener("reset", esconderResultado);
document.querySelectorAll("[data-exemplo]").forEach((botao) =>
  botao.addEventListener("click", () => preencherExemplo(botao.dataset.exemplo))
);
