(function () {
  var statusTexto = document.getElementById("status-texto");
  var statusDetalhe = document.getElementById("status-detalhe");

  fetch("/health", { cache: "no-store" })
    .then(function (resposta) { return resposta.json(); })
    .then(function (dados) {
      statusTexto.textContent = "Servidor online: " + dados.status;
      statusDetalhe.textContent = "GET /health respondeu com sucesso.";
      statusTexto.className = "ok";
    })
    .catch(function (erro) {
      statusTexto.textContent = "Servidor indisponível";
      statusDetalhe.textContent = "Não foi possível acessar GET /health.";
      statusTexto.className = "erro";
    });
})();
