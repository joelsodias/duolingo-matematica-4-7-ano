(function () {
  // ========================================================================
  // Duolingo Matemática — Frontend HTML/JS puro (Task 4)
  // Navegação: ano → tópico → lição → exercício → feedback
  // Consome GET /api/content/* e, na submissão, tenta POST /api/tentativas;
  // como Task 5 ainda não existe, faz fallback para validação local contra
  // resposta_esperada do exercício.
  // ========================================================================

  var DEFAULT_BASE = "http://localhost:8000";
  var STORAGE_KEY = "apiBaseUrl";
  var ALUNO_ID = "default";

  // ------------------------------------------------------------------
  // Configuração da base URL da API (localStorage)
  // ------------------------------------------------------------------
  function lerApiBaseUrl() {
    var url = localStorage.getItem(STORAGE_KEY);
    return url || DEFAULT_BASE;
  }

  function salvarApiBaseUrl(url) {
    localStorage.setItem(STORAGE_KEY, url);
  }

  function apiUrl(caminho) {
    return lerApiBaseUrl() + "/api/content" + caminho;
  }

  // ------------------------------------------------------------------
  // Elementos do DOM
  // ------------------------------------------------------------------
  var els = {
    statusTexto: document.getElementById("status-texto"),
    statusDetalhe: document.getElementById("status-detalhe"),
    telaAnos: document.getElementById("tela-anos"),
    telaTopicos: document.getElementById("tela-topicos"),
    telaLicoes: document.getElementById("tela-licoes"),
    telaExercicios: document.getElementById("tela-exercicios"),
    telaExercicio: document.getElementById("tela-exercicio"),
    telaFeedback: document.getElementById("tela-feedback"),
    listaAnos: document.getElementById("lista-anos"),
    listaTopicos: document.getElementById("lista-topicos"),
    listaLicoes: document.getElementById("lista-licoes"),
    listaExercicios: document.getElementById("lista-exercicios"),
    anosVazio: document.getElementById("anos-vazio"),
    topicosVazio: document.getElementById("topicos-vazio"),
    licoesVazio: document.getElementById("licoes-vazio"),
    exerciciosVazio: document.getElementById("exercicios-vazio"),
    erroExercicio: document.getElementById("erro-exercicio"),
    exercicioConteudo: document.getElementById("exercicio-conteudo"),
    exercicioTipo: document.getElementById("exercicio-tipo"),
    exercicioEnunciado: document.getElementById("exercicio-enunciado"),
    btnMostraDica: document.getElementById("btn-mostra-dica"),
    exercicioDica: document.getElementById("exercicio-dica"),
    formResposta: document.getElementById("form-resposta"),
    respostaAluno: document.getElementById("resposta-aluno"),
    imagemExercicio: document.getElementById("imagem-exercicio"),
    imagemNome: document.getElementById("imagem-nome"),
    imagemPreview: document.getElementById("imagem-preview"),
    btnEnviar: document.getElementById("btn-enviar"),
    feedbackExercicio: document.getElementById("feedback-exercicio"),
    acoesExercicio: document.getElementById("acoes-exercicio"),
    btnProximoExercicio: document.getElementById("btn-proximo-exercicio"),
    btnVoltarExercicioApos: document.getElementById("btn-voltar-exercicio-apos"),
    feedbackTitulo: document.getElementById("feedback-titulo"),
    feedbackMensagem: document.getElementById("feedback-mensagem"),
    feedbackExplicacao: document.getElementById("feedback-explicacao"),
    btnProximoFeedback: document.getElementById("btn-proximo-exercicio-feedback"),
    btnVoltarFeedback: document.getElementById("btn-voltar-feedback"),
    apiBaseUrl: document.getElementById("api-base-url"),
    salvarApiBase: document.getElementById("salvar-api-base"),
    apiBaseAtual: document.getElementById("api-base-atual"),
    btnRecarregarAnos: document.getElementById("btn-recarregar-anos")
  };

  // ------------------------------------------------------------------
  // Estado de navegação
  // ------------------------------------------------------------------
  var estado = {
    ano: null,
    topico: null,
    licao: null,
    exercicios: [],
    exercicioIndex: 0,
    exercicio: null,
    imagemFile: null
  };

  // ------------------------------------------------------------------
  // Telas (uma só página, alternadas por classes CSS)
  // ------------------------------------------------------------------
  function esconderTodasTelas() {
    [els.telaAnos, els.telaTopicos, els.telaLicoes, els.telaExercicios,
     els.telaExercicio, els.telaFeedback].forEach(function (tela) {
      tela.classList.remove("visivel");
      tela.classList.add("hidden");
    });
  }

  function mostrarTela(id) {
    esconderTodasTelas();
    var tela = document.getElementById(id);
    if (tela) {
      tela.classList.remove("hidden");
      tela.classList.add("visivel");
    }
  }

  function mostrarErro(elemento, mensagem) {
    if (!elemento) return;
    elemento.textContent = mensagem;
    elemento.classList.remove("hidden");
  }

  function esconderErro(elemento) {
    if (!elemento) return;
    elemento.classList.add("hidden");
  }

  // ------------------------------------------------------------------
  // Helpers de renderização
  // ------------------------------------------------------------------
  function botao(texto, classe, id) {
    var html = "<button class='" + (classe || "") + "'";
    if (id) html += " id='" + id + "'";
    html += ">" + texto + "</button>";
    return html;
  }

  function renderBotaoItem(texto, classe, id) {
    return "<div class='item'" + (id ? " id='" + id + "'" : "") +
      "><button class='" + (classe || "item-botao") + "'>" + texto + "</button></div>";
  }

  // ------------------------------------------------------------------
  // Step 2: funções de fetch e renderização
  // ------------------------------------------------------------------

  async function carregarAnos() {
    esconderErro(els.anosVazio);
    try {
      var resposta = await fetch(apiUrl("/anos"), { cache: "no-store" });
      if (!resposta.ok) throw new Error("HTTP " + resposta.status);
      var anos = await resposta.json();
      els.listaAnos.innerHTML = "";
      if (!anos || anos.length === 0) {
        els.anosVazio.classList.remove("hidden");
        return;
      }
      anos.forEach(function (ano) {
        els.listaAnos.innerHTML += renderBotaoItem(
          ano.nome + (ano.descricao ? " — " + ano.descricao : ""),
          "item-botao primario", "ano-" + ano.id
        );
        var btn = document.getElementById("ano-" + ano.id);
        btn.addEventListener("click", (function (a) { return function () { selecionarAno(a); }; })(ano));
      });
    } catch (erro) {
      mostrarErro(els.anosVazio, "Não foi possível carregar os anos: " + erro.message);
      els.anosVazio.classList.remove("muted");
      els.anosVazio.classList.add("erro");
    }
  }

  function selecionarAno(ano) {
    estado.ano = ano;
    estado.topico = null;
    estado.licao = null;
    document.getElementById("topicos-titulo").textContent = "Tópicos — " + ano.nome;
    carregarTopicos(ano.id);
    mostrarTela("tela-topicos");
  }

  async function carregarTopicos(anoId) {
    esconderErro(els.topicosVazio);
    els.listaTopicos.innerHTML = "<p class='muted'>Carregando…</p>";
    try {
      var resposta = await fetch(apiUrl("/anos/" + anoId + "/topicos"), { cache: "no-store" });
      if (!resposta.ok) throw new Error("HTTP " + resposta.status);
      var topicos = await resposta.json();
      els.listaTopicos.innerHTML = "";
      if (!topicos || topicos.length === 0) {
        els.topicosVazio.classList.remove("hidden");
        return;
      }
      topicos.forEach(function (topico) {
        els.listaTopicos.innerHTML += renderBotaoItem(
          topico.nome + (topico.descricao ? " — " + topico.descricao : ""),
          "item-botao", "topico-" + topico.id
        );
        var btn = document.getElementById("topico-" + topico.id);
        btn.addEventListener("click", (function (t) { return function () { selecionarTopico(t); }; })(topico));
      });
    } catch (erro) {
      mostrarErro(els.topicosVazio, "Não foi possível carregar os tópicos: " + erro.message);
      els.topicosVazio.classList.remove("muted");
      els.topicosVazio.classList.add("erro");
    }
  }

  function selecionarTopico(topico) {
    estado.topico = topico;
    estado.licao = null;
    document.getElementById("licoes-titulo").textContent = "Lições — " + topico.nome;
    carregarLicoes(topico.id);
    mostrarTela("tela-licoes");
  }

  async function carregarLicoes(topicoId) {
    esconderErro(els.licoesVazio);
    els.listaLicoes.innerHTML = "<p class='muted'>Carregando…</p>";
    try {
      var resposta = await fetch(apiUrl("/topicos/" + topicoId + "/licoes"), { cache: "no-store" });
      if (!resposta.ok) throw new Error("HTTP " + resposta.status);
      var licoes = await resposta.json();
      els.listaLicoes.innerHTML = "";
      if (!licoes || licoes.length === 0) {
        els.licoesVazio.classList.remove("hidden");
        return;
      }
      licoes.forEach(function (licao) {
        els.listaLicoes.innerHTML += renderBotaoItem(
          licao.titulo,
          "item-botao", "licao-" + licao.id
        );
        var btn = document.getElementById("licao-" + licao.id);
        btn.addEventListener("click", (function (l) { return function () { selecionarLicao(l); }; })(licao));
      });
    } catch (erro) {
      mostrarErro(els.licoesVazio, "Não foi possível carregar as lições: " + erro.message);
      els.licoesVazio.classList.remove("muted");
      els.licoesVazio.classList.add("erro");
    }
  }

  function selecionarLicao(licao) {
    estado.licao = licao;
    estado.exercicios = [];
    estado.exercicioIndex = 0;
    estado.exercicio = null;
    document.getElementById("exercicios-titulo").textContent = "Exercícios — " + licao.titulo;
    carregarExercicios(licao.id);
    mostrarTela("tela-exercicios");
  }

  async function carregarExercicios(licaoId) {
    esconderErro(els.exerciciosVazio);
    els.listaExercicios.innerHTML = "<p class='muted'>Carregando…</p>";
    try {
      var resposta = await fetch(apiUrl("/licoes/" + licaoId + "/exercicios"), { cache: "no-store" });
      if (!resposta.ok) throw new Error("HTTP " + resposta.status);
      var exercicios = await resposta.json();
      estado.exercicios = exercicios || [];
      estado.exercicioIndex = 0;
      els.listaExercicios.innerHTML = "";
      if (!estado.exercicios.length) {
        els.exerciciosVazio.classList.remove("hidden");
        return;
      }
      estado.exercicios.forEach(function (exercicio, idx) {
        els.listaExercicios.innerHTML += renderBotaoItem(
          (idx + 1) + ". " + exercicio.enunciado,
          "item-botao", "exercicio-" + exercicio.id
        );
        var btn = document.getElementById("exercicio-" + exercicio.id);
        btn.addEventListener("click", (function (e) { return function () { abrirExercicio(e); }; })(exercicio));
      });
    } catch (erro) {
      mostrarErro(els.exerciciosVazio, "Não foi possível carregar os exercícios: " + erro.message);
      els.exerciciosVazio.classList.remove("muted");
      els.exerciciosVazio.classList.add("erro");
    }
  }

  function abrirExercicio(exercicio) {
    estado.exercicio = exercicio;
    estado.exercicioIndex = estado.exercicios.findIndex(function (e) { return e.id === exercicio.id; });
    if (estado.exercicioIndex < 0) estado.exercicioIndex = 0;
    estado.imagemFile = null;
    els.imagemExercicio.value = "";
    els.imagemNome.textContent = "";
    els.imagemPreview.classList.add("hidden");
    els.imagemPreview.src = "";
    els.respostaAluno.value = "";
    els.feedbackExercicio.classList.add("hidden");
    els.feedbackExercicio.textContent = "";
    els.acoesExercicio.classList.add("hidden");
    esconderErro(els.erroExercicio);
    document.getElementById("exercicio-titulo").textContent = "Exercício";
    els.exercicioTipo.textContent = (estado.exercicio.tipo || "multipla_escolha");
    els.exercicioEnunciado.textContent = estado.exercicio.enunciado;
    if (estado.exercicio.dica) {
      els.btnMostraDica.classList.remove("hidden");
      els.exercicioDica.classList.add("hidden");
      els.exercicioDica.textContent = "Dica: " + estado.exercicio.dica;
    } else {
      els.btnMostraDica.classList.add("hidden");
    }
    carregarExercicioDetalhe(estado.exercicio.id);
    mostrarTela("tela-exercicio");
  }

  async function carregarExercicioDetalhe(exercicioId) {
    try {
      var resposta = await fetch(apiUrl("/exercicios/" + exercicioId), { cache: "no-store" });
      if (!resposta.ok) throw new Error("HTTP " + resposta.status);
      var detalhe = await resposta.json();
      estado.exercicio = detalhe;
      els.exercicioEnunciado.textContent = detalhe.enunciado;
      els.exercicioTipo.textContent = detalhe.tipo || "multipla_escolha";
      if (detalhe.dica) {
        els.btnMostraDica.classList.remove("hidden");
        els.exercicioDica.textContent = "Dica: " + detalhe.dica;
      } else {
        els.btnMostraDica.classList.add("hidden");
        els.exercicioDica.classList.add("hidden");
      }
      els.exercicioConteudo.classList.remove("hidden");
    } catch (erro) {
      mostrarErro(els.erroExercicio, "Não foi possível carregar o exercício: " + erro.message);
    }
  }

  // ------------------------------------------------------------------
  // Validação local (fallback quando POST /api/tentativas não existe — Task 5)
  // ------------------------------------------------------------------
  function normalizar(texto) {
    return String(texto == null ? "" : texto).trim().toLowerCase().replace(/\s+/g, " ");
  }

  function lerImagemComoDataUrl(arquivo) {
    return new Promise(function (resolve, reject) {
      var leitor = new FileReader();
      leitor.onload = function () { resolve(leitor.result); };
      leitor.onerror = function () { reject(leitor.error); };
      leitor.readAsDataURL(arquivo);
    });
  }

  // enviarResposta(exercicioId, resposta, imagemFile) — Step 2
  async function enviarResposta(exercicioId, resposta, imagemFile) {
    var url = lerApiBaseUrl() + "/api/tentativas";
    var corpo = {
      exercicio_id: exercicioId,
      aluno_id: ALUNO_ID,
      resposta_aluno: resposta
    };
    if (imagemFile) {
      try { corpo.imagem_url = await lerImagemComoDataUrl(imagemFile); } catch (e) { /* ignora imagem se falhar */ }
    }

    // Tenta POST /api/tentativas (Task 5 ainda não existe → espera 404/erro)
    try {
      var respostaHttp = await fetch(url, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(corpo)
      });
      if (respostaHttp.ok) {
        var dados = await respostaHttp.json();
        return {
          correto: dados.correto,
          explicacao: dados.explicacao_materia || dados.feedback_ia || null,
          fonte: "servidor"
        };
      }
    } catch (erro) {
      // rede indisponível → segue para fallback local
    }

    // Fallback local: valida contra resposta_esperada do exercício (Task 4)
    var exercicio = estado.exercicio;
    var esperado = exercicio && exercicio.resposta_esperada;
    var correto = esperado ? normalizar(resposta) === normalizar(esperado) : null;
    var explicacao = null;
    if (correto === true) {
      explicacao = null;
    } else if (exercicio && exercicio.dica) {
      explicacao = "Resposta esperada: " + exercicio.resposta_esperada + ". " + exercicio.dica;
    } else if (exercicio && exercicio.resposta_esperada) {
      explicacao = "Resposta esperada: " + exercicio.resposta_esperada;
    }
    return { correto: correto, explicacao: explicacao, fonte: "local" };
  }

  // ------------------------------------------------------------------
  // Feedback
  // ------------------------------------------------------------------
  function mostrarFeedback(resultado) {
    var correto = resultado.correto;
    var fonte = resultado.fonte;
    var acerto = correto === true;

    els.telaFeedback.classList.remove("hidden"); // prepara (será exibida ao navegar)
    document.getElementById("cartao-feedback").className = "cartao-feedback " + (acerto ? "acerto" : "erro");

    if (acerto) {
      els.feedbackTitulo.textContent = "Acertou! 🎉";
      els.feedbackMensagem.textContent = "Resposta correta.";
    } else if (correto === false) {
      els.feedbackTitulo.textContent = "Não foi desta vez.";
      els.feedbackMensagem.textContent = "Resposta incorreta. Tente novamente ou veja a explicação abaixo.";
    } else {
      els.feedbackTitulo.textContent = "Resposta enviada";
      els.feedbackMensagem.textContent = "Não foi possível validar automaticamente (sem resposta esperada).";
    }

    if (resultado.explicacao) {
      els.feedbackExplicacao.textContent = resultado.explicacao;
      els.feedbackExplicacao.classList.remove("hidden");
    } else {
      els.feedbackExplicacao.classList.add("hidden");
    }

    var rotuloFonte = fonte === "servidor" ? " (validado pelo servidor)" : " (validação local)";
    var msg = els.feedbackMensagem.textContent;
    els.feedbackMensagem.textContent = msg + rotuloFonte;

    // "Próximo exercício" só faz sentido se houver próximo
    var proximo = estado.exercicios[estado.exercicioIndex + 1];
    if (proximo) {
      els.btnProximoFeedback.classList.remove("hidden");
      els.btnProximoFeedback.onclick = function () {
        abrirExercicio(proximo);
      };
    } else {
      els.btnProximoFeedback.classList.add("hidden");
    }

    els.btnVoltarFeedback.onclick = function () {
      mostrarTela("tela-exercicios");
    };

    mostrarTela("tela-feedback");
  }

  // ------------------------------------------------------------------
  // Event listeners
  // ------------------------------------------------------------------
  function inicializar() {
    // Voltar entre níveis de navegação
    document.getElementById("btn-voltar-anos").addEventListener("click", function () {
      estado.topico = null; estado.licao = null;
      carregarAnos(); mostrarTela("tela-anos");
    });
    document.getElementById("btn-voltar-topicos").addEventListener("click", function () {
      estado.licao = null;
      carregarTopicos(estado.ano.id); mostrarTela("tela-topicos");
    });
    document.getElementById("btn-voltar-licoes").addEventListener("click", function () {
      carregarLicoes(estado.topico.id); mostrarTela("tela-licoes");
    });
    document.getElementById("btn-voltar-exercicios").addEventListener("click", function () {
      carregarExercicios(estado.licao.id); mostrarTela("tela-exercicios");
    });
    els.btnRecarregarAnos.addEventListener("click", carregarAnos);

    // Dica
    els.btnMostraDica.addEventListener("click", function () {
      els.exercicioDica.classList.toggle("hidden");
      els.btnMostraDica.textContent = els.exercicioDica.classList.contains("hidden")
        ? "Mostrar dica" : "Esconder dica";
    });

    // Preview da imagem opcional
    els.imagemExercicio.addEventListener("change", function () {
      var arquivo = els.imagemExercicio.files && els.imagemExercicio.files[0];
      estado.imagemFile = arquivo || null;
      if (!arquivo) {
        els.imagemNome.textContent = "";
        els.imagemPreview.classList.add("hidden");
        els.imagemPreview.src = "";
        return;
      }
      els.imagemNome.textContent = arquivo.name;
      if (arquivo.type && arquivo.type.indexOf("image/") === 0) {
        var url = URL.createObjectURL(arquivo);
        els.imagemPreview.src = url;
        els.imagemPreview.classList.remove("hidden");
      }
    });

    // Envio da resposta
    els.formResposta.addEventListener("submit", function (evento) {
      evento.preventDefault();
      var resposta = els.respostaAluno.value;
      if (resposta.trim() === "") {
        mostrarErro(els.erroExercicio, "Digite uma resposta antes de enviar.");
        return;
      }
      esconderErro(els.erroExercicio);
      els.btnEnviar.disabled = true;
      els.btnEnviar.textContent = "Enviando…";

      enviarResposta(estado.exercicio.id, resposta, estado.imagemFile)
        .then(function (resultado) {
          mostrarFeedback(resultado);
        })
        .catch(function (erro) {
          mostrarErro(els.erroExercicio, "Erro ao enviar a resposta: " + erro.message);
          els.btnEnviar.disabled = false;
          els.btnEnviar.textContent = "Enviar";
        });
    });

    // Configuração da base URL da API
    els.apiBaseUrl.value = lerApiBaseUrl();
    els.apiBaseAtual.textContent = "Atual: " + lerApiBaseUrl();
    els.salvarApiBase.addEventListener("click", function () {
      var url = els.apiBaseUrl.value.trim();
      if (!url) {
        alert("Informe uma URL válida.");
        return;
      }
      salvarApiBaseUrl(url);
      els.apiBaseAtual.textContent = "Atual: " + lerApiBaseUrl();
      els.apiBaseUrl.value = lerApiBaseUrl();
    });

    // Health check do servidor (mantém o status da tela inicial)
    fetch("/health", { cache: "no-store" })
      .then(function (resposta) { return resposta.json(); })
      .then(function (dados) {
        els.statusTexto.textContent = "Servidor online: " + dados.status;
        els.statusDetalhe.textContent = "GET /health respondeu com sucesso.";
        els.statusTexto.className = "ok";
      })
      .catch(function () {
        els.statusTexto.textContent = "Servidor indisponível";
        els.statusDetalhe.textContent = "Não foi possível acessar GET /health. Verifique se o backend está rodando em " + lerApiBaseUrl();
        els.statusTexto.className = "erro";
      });

    // Inicia o fluxo
    carregarAnos();
    mostrarTela("tela-anos");
  }

  inicializar();
})();
