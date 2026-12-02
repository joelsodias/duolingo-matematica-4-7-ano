# Design — Sistema tipo Duolingo de Matemática (4º ao 7º ano, currículo MEC)

**Objetivo:** 0007-duolingo-matematica-4-7-ano  
**Autor:** AI-Agent  
**Data:** 02/12/2026  
**Status:** Em revisão — aguardando aprovação do responsável

---

## 1. Intenção e o porquê

Construir um sistema web, acessível pelo tablet da filha na rede local de casa, que funcione como um "Duolingo de matemática": lições curtas por ano (4º, 5º, 6º e 7º), exercícios com feedback imediato, registro de andamento/resultados, explicação da matéria quando houver erro, envio de imagens para demonstrar cálculos, e avaliação de cálculos por IA (roda localmente na rede, sem depender de internet para o núcleo).

O gatilho é a dificuldade da filha em conceitos básicos (ex.: troca de sinal ao passar termos de lado em equações) enquanto ela já tenta equações de 1ª e 2ª incógnitas, como o exemplo da imagem (`x/2 − 4/5 = 1/3 + x`).

---

## 2. Metas e não-metas

### Metas
- Web app acessível pelo tablet na rede local (IP da máquina que hospeda).
- Conteúdo mapeado por ano escolar (4º ao 7º ano), alinhado ao currículo MEC brasileiro.
- Lições didáticas curtas com teoria resumida e exemplos resolvidos.
- Exercícios interativos com múltipla tentativa e feedback imediato.
- Registro persistente de andamento (lições concluídas, exercícios feitos, acertos/erros, datas).
- Envio de fotos/imagens pelo tablet para anexar a um exercício (demonstração de cálculo à mão).
- Avaliação do cálculo feito pela filha via IA conectada a modelos online e gratuitos.
- Exibição de explicação da matéria quando o aluno erra um exercício.
- Infra em containers (Docker Compose) para reposicionar em outra máquina facilmente.
- Requer conexão com internet para a IA (provedor online gratuito); o restante do sistema funciona na rede local.

### Não-metas (fora do escopo inicial)
- Correção automática de equações simbólicas complexas sem IA (a IA avalia; o sistema valida o que for determinístico).
- Sistema de cadastro de múltiplos alunos com login complexo (um único aluno por dispositivo é o foco; pode evoluir depois).
- Gamificação pesada (pontos, streak, leagues). Pode vir como evolução.
- Aplicativo nativo (Android/iOS). É web, acessível pelo navegador do tablet.
- Preparação para vestibular ou ensino médio. Foco: 4º ao 7º ano.

### Anti-goals (o que seria falha mesmo que funcione)
- Exigir internet externa para a IA funcionar na rede local.
- Armazenar dados da criança em nuvem de terceiros.
- Exigir instalação de algo no tablet além do navegador.

---

## 3. Restrições

- Rede local doméstica; o tablet acessa via Wi-Fi o IP da máquina anfitriã.
- Tudo containerizado (Docker Compose) para portar para outra máquina.
- Banco de dados simples e portável: SQLite (arquivo único) + pasta de uploads de imagens.
- IA via provedor online gratuito; chave de API fica em variável de ambiente/arquivo `.env` fora do repositório (nunca em código ou logs).
- Requer conexão com internet para chamar a IA; lições e exercícios funcionam offline na rede local.
- Linguagem principal: Python (boa integração com IA e manipulação de expressões matemáticas).
- Frontend: HTML/JS puro servido pelo backend, sem etapa de build, para facilitar manutenção.

---

## 4. Abordagens consideradas

| Abordagem | Descrição | Prós | Contras | Decisão |
|-----------|-----------|------|---------|---------|
| **A. Python + FastAPI + SQLite + IA online gratuita (Docker Compose)** | Backend Python, banco arquivo, IA em provedor online gratuito (ex.: Google Gemini, Groq) | Banco portável, Python ideal para IA/matemática, containers fáceis de mover, modelos online capazes sem precisar de placa de vídeo local | Depende de internet e chave gratuita do provedor | **Escolhida** |
| B. Python + FastAPI + SQLite + Ollama local | Backend Python, banco arquivo, IA local em container | Tudo offline na rede local | Requer placa de vídeo para bom desempenho; seu computador não tem, então a IA ficaria lenta/fraca | Descartada |
| C. Node.js + banco SQL remoto + IA de nuvem | Stack JS, banco externo, API paga de IA | Mais rápido de começar | Depende de internet e chave paga; não cabe no requisito "rede local / outra máquina fácil" | Descartada |

**Por que a A:** atende todos os requisitos do usuário (rede local para o app, containers, banco portável, Python para matemática) e usa IA online gratuita, que não depende de placa de vídeo local.

---

## 5. Arquitetura (o "como" decidido)

### 5.1 Partes do sistema

1. **Backend (FastAPI, Python)** — expõe REST para lições, exercícios, envios de resposta, upload de imagens, consulta de andamento e chamada à IA.
2. **Frontend (HTML/JS puro)** — servido pelo backend; navegação por ano → lição → exercício; formulário de resposta; campo de upload de imagem; painel de andamento.
3. **Banco de dados** — SQLite (`data/app.db`): tabelas de conteúdos, lições, exercícios, tentativas/respostas, andamento do aluno, uploads de imagem.
4. **IA** — chamada a provedor de modelos online e gratuitos (ex.: Google Gemini via Google AI Studio, ou Groq) a partir do backend Python. O backend envia o enunciado + a resolução da filha (texto digitado ou transcrito da imagem) e recebe veredito, onde errou e explicação da matéria. A chave do provedor fica em `.env` fora do repositório.
5. **Armazenamento de imagens** — pasta `uploads/` no host, mapeada no container.

### 5.2 Comunicação IA (avaliação de cálculo)

Fluxo:
1. Filha responde um exercício (digita ou envia foto da resolução à mão).
2. Se enviar foto, o backend pode (opcionalmente, via OCR simples ou diretamente a imagem) encaminhar para a IA. No MVP, a filha digita a resolução passo a passo ou a resposta final, e pode anexar a foto como evidência.
3. O backend monta o prompt para o provedor online gratuito: "Avalie se a resolução da equação x/2 − 4/5 = 1/3 + x está correta. Se estiver errada, aponte o erro (ex.: troca de sinal ao passar -4/5 de lado) e explique o conceito da matéria."
4. A IA retorna veredito + explicação. O backend grava o resultado e mostra para a filha.

### 5.3 Banco de dados (SQLite)

Tabelas:
- `ano_escolar` (id, nome, descricao)
- `topico` (id, ano_id, nome, descricao, ordem)
- `licao` (id, topico_id, titulo, conteudo_teoria, exemplos_resolvidos, ordem)
- `exercicio` (id, licao_id, enunciado, tipo, resposta_esperada, dica, ordem)
- `tentativa` (id, exercicio_id, aluno_id, resposta_aluno, imagem_url, correto, feedback_ia, explicacao_materia, data)
- `andamento` (aluno_id, licao_id, concluido, data_conclusao, exercicios_feitos, acertos)

---

## 6. Mapeamento de conteúdos (4º ao 7º ano — currículo MEC)

Conteúdos didáticos organizados por ano e tópico, com ênfase nos conceitos onde a filha costuma esbarrar (troca de sinal, operações com frações, equações).

### 4º ano
- **Números naturais:** leitura, escrita, comparação, ordenação; adição e subtração (incluindo resolução de problemas).
- **Multiplicação e divisão:** tabuada, propriedades, divisão com e sem resto.
- **Frações iniciais:** reconhecimento de frações como partes de um todo; frações equivalentes básicas.
- **Grandezas e medidas:** comprimento, massa, capacidade, tempo, dinheiro; conversões simples.
- **Geometria:** polígonos, perímetro, área por contagem de quadrados unitários.
- **Tratamento da informação:** tabelas simples, pictogramas, barras.

### 5º ano
- **Números naturais e decimais:** operações com números grandes; introdução aos decimais (centésimos, décimos) no contexto do dinheiro.
- **Frações:** adição e subtração de frações com mesmo denominador; comparação e ordenação.
- **Geometria:** tipos de ângulos, triângulos, quadriláteros; perímetro e área de retângulo e quadrado.
- **Proporcionalidade introdutória:** razão simples, escala.
- **Probabilidade introdutória:** certo, possível, impossível.

### 6º ano
- **Números racionais (frações e decimais):** as quatro operações com frações; MDC e MMC; simplificação de frações; troca de sinal em operações com números relativos (intro).
- **Números relativos (inteiros):** reta numérica, adição e subtração de números positivos e negativos — **ponto crítico: troca de sinal ao mover termos**.
- **Geometria:** circunferência e círculo; poliedros; volume de prisma reto.
- **Grandes proporcionais:** razão e proporção; regra de três simples; porcentagem.
- **Estatística:** média, moda, mediana em dados simples.

### 7º ano
- **Conjuntos e numeração:** operações com conjuntos; numeração em diferentes bases (intro).
- **Álgebra:** linguagem algébrica, monômios e polinômios, operações com expressões algébricas.
- **Equações do 1º grau:** equações de 1ª incógnita com frações (ex.: `x/2 − 4/5 = 1/3 + x`), equações de 2ª incógnita por substituição e adição — **foco atual da filha**.
- **Funções:** função do 1º grau, representação tabular e gráfica.
- **Geometria:** semelhança de triângulos, teorema de Pitágoras (intro), área e volume de sólidos.
- **Probabilidade e estatística:** eventos, probabilidade simples; interpretação de gráficos.

### Sequência sugerida para a filha (caminho personalizado)
Dado que ela está em equações de 1ª e 2ª incógnitas mas esbarra em troca de sinal, o sistema deve oferecer um **caminho de reforço**:
1. Números relativos: adição/subtração de positivos e negativos (troca de sinal).
2. Equações de 1ª incógnita com números inteiros.
3. Equações de 1ª incógnita com frações (como o da imagem: MDC, passo a passo).
4. Equações de 2ª incógnita (substituição/adição).

---

## 7. Fluxo de uso (exemplo com a imagem)

1. Filha abre o navegador no tablet e acessa `http://<IP-da-maquina>:8000`.
2. Escolhe "7º ano → Álgebra → Equações de 1º grau".
3. Vê a lição com teoria e exemplo resolvido (incluindo troca de sinal).
4. Recebe o exercício: `x/2 − 4/5 = 1/3 + x`.
5. Digita os passos da resolução e/ou tira foto do caderno e anexa.
6. O sistema avalia (validação determinística do resultado final + IA para os passos).
7. Se estiver errado, mostra: "Você errou na troca de sinal ao passar -4/5 para o outro lado: ele vira +4/5." + explicação da matéria + exemplo semelhante para tentar novamente.
8. O andamento é salvo: exercício feito, acerto/erro, data, imagem anexada.

---

## 8. O que fica para o builder (decisões de implementação)

- Escolha exata do modelo Ollama (leviano, em português, que raciocine bem matemática).
- Estrutura detalhada das tabelas SQLite e queries.
- Layout visual do frontend (cores, fontes, componentes).
- Como o OCR/transcrição da imagem será tratado no MVP (digitação manual + anexo de imagem é o mínimo viável; OCR opcional).
- Definição do `.env.example` e variáveis de ambiente (URL do Ollama, porta, etc.).
- Scripts de `docker-compose.yml` e Dockerfiles.
- Testes mínimos (validação de exercícios, gravação de tentativa).

---

## 9. Riscos e mitigações

| Risco | Mitigação |
|-------|-----------|
| Modelo online gratuito não responde bem em português para matemática | Testar provedores/modelos alternativos (Gemini, Groq) e ajustar prompt; manter fallback de explicação estática da matéria |
| Limite gratuito da API esgotado (rate limit) | Usar modelo leve e curto nos prompts; cachear explicações comuns; avisar o usuário para trocar de provedor se necessário |
| Tablet não encontra a IP da máquina | Documentar como descobrir o IP (`ipconfig` / `ifconfig`) e liberar o firewall da porta 8000 |
| Imagem enviada não é legível para a IA | No MVP, a filha digita a resolução; a imagem é evidência anexada. OCR é evolução futura |
| Perder dados ao mover para outra máquina | Banco SQLite é um arquivo; basta copiar a pasta `data/` e `uploads/` |

---

## 10. Próximo passo após aprovação

Invocar `superpowers:writing-plans` para gerar o plano de implementação faseado, então começar a construir os containers e o backend.

---

**Preciso da sua aprovação deste design antes de construir qualquer coisa.** Se algo precisa mudar (conteúdos, stack, escopo), me avise e ajusto o documento.
