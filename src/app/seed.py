"""Seed de conteúdos MEC (4º ao 7º ano) para o banco de dados.

Insere anos escolares, tópicos, lições com teoria e exercícios com
enunciado, resposta esperada e dica. O 7º ano inclui Álgebra → Equações
de 1º grau com a equação x/2 − 4/5 = 1/3 + x.
"""

from sqlalchemy.orm import Session

from app.models import AnoEscolar, Exercicio, Licao, Topico


def _ano(session: Session, nome: str, descricao: str) -> AnoEscolar:
    ano = AnoEscolar(nome=nome, descricao=descricao)
    session.add(ano)
    session.flush()
    return ano


def _topico(
    session: Session, ano: AnoEscolar, nome: str, descricao: str, ordem: int
) -> Topico:
    topico = Topico(ano_id=ano.id, nome=nome, descricao=descricao, ordem=ordem)
    session.add(topico)
    session.flush()
    return topico


def _licao(
    session: Session,
    topico: Topico,
    titulo: str,
    teoria: str,
    exemplos: str,
    ordem: int,
) -> Licao:
    licao = Licao(
        topico_id=topico.id,
        titulo=titulo,
        conteudo_teoria=teoria,
        exemplos_resolvidos=exemplos,
        ordem=ordem,
    )
    session.add(licao)
    session.flush()
    return licao


def _exercicio(
    session: Session,
    licao: Licao,
    enunciado: str,
    resposta_esperada: str,
    dica: str,
    tipo: str = "multipla_escolha",
    ordem: int = 0,
) -> Exercicio:
    exercicio = Exercicio(
        licao_id=licao.id,
        enunciado=enunciado,
        tipo=tipo,
        resposta_esperada=resposta_esperada,
        dica=dica,
        ordem=ordem,
    )
    session.add(exercicio)
    return exercicio


def seed_conteudos(session: Session) -> None:
    """Insere anos 4º-7º, tópicos, lições com teoria e exercícios (MEC).

    É idempotente: se o banco já estiver populado, não insere novamente.
    """
    if session.query(AnoEscolar).count() > 0:
        return  # banco já populado

    # =====================================================================
    # 4º ANO
    # =====================================================================
    ano4 = _ano(session, "4º ano", "Anos iniciais do ensino fundamental (MEC).")

    t = _topico(
        session, ano4, "Números naturais",
        "Leitura, escrita, comparação e ordenação; adição e subtração.",
        1,
    )
    l = _licao(
        session, t, "Lendo e escrevendo números naturais",
        "Números naturais são formados por algarismos. Cada posição vale dez vezes "
        "mais que a da direita (unidades, dezenas, centenas...). Para ler um número, "
        "agrupe os algarismos em centenas, dezenas e unidades.",
        "Exemplo: 523 = 5 centenas, 2 dezenas, 3 unidades → quinhentos e vinte e três.",
        1,
    )
    _exercicio(
        session, l, "Escreva por extenso o número 523.",
        "quinhentos e vinte e três",
        "Separe em centenas (5), dezenas (2) e unidades (3).",
        ordem=1,
    )
    _exercicio(
        session, l, "Qual é o algarismo das dezenas de 3.482?",
        "8",
        "O algarismo das dezenas é o segundo da direita para a esquerda.",
        ordem=2,
    )

    l = _licao(
        session, t, "Adição e subtração de números naturais",
        "Adicionar é juntar quantidades; subtrair é tirar ou comparar. Ao somar ou "
        "subtrair por escrito, alinhe os algarismos das mesmas ordens (unidades com "
        "unidades, dezenas com dezenas) e vá da direita para a esquerda.",
        "Exemplo: 258 + 147. Unidades: 8+7=15 (escreve 5, leva 1). Dezenas: 5+4+1=10. Centenas: 2+1+1=4. Resultado: 405.",
        2,
    )
    _exercicio(
        session, l, "Quanto é 258 + 147?",
        "405",
        "Alinhe unidades com unidades e dezenas com dezenas; lembre-se de levar um quando a soma passar de 9.",
        ordem=1,
    )
    _exercicio(
        session, l, "Quanto é 630 − 275?",
        "355",
        "Subtraia da direita para a esquerda; quando necessário, peça emprestado da ordem à esquerda.",
        ordem=2,
    )

    t = _topico(
        session, ano4, "Multiplicação e divisão",
        "Tabuada, propriedades da multiplicação, divisão com e sem resto.",
        2,
    )
    l = _licao(
        session, t, "Tabuada de multiplicar",
        "Multiplicar é adicionar o mesmo número várias vezes. A tabuada ajuda a "
        "memorizar esses resultados para calcular mais rápido.",
        "Exemplo: 6 × 9 significa somar 6 nove vezes (ou 9 seis vezes) = 54.",
        1,
    )
    _exercicio(
        session, l, "Quanto é 6 × 9?",
        "54",
        "Lembre da tabuada do 6: 6, 12, 18, 24, 30, 36, 42, 48, 54.",
        ordem=1,
    )
    _exercicio(
        session, l, "Quanto é 8 × 7?",
        "56",
        "Use a tabuada do 8 ou do 7; o resultado é o mesmo (propriedade da ordem).",
        ordem=2,
    )

    l = _licao(
        session, t, "Divisão com e sem resto",
        "Dividir é separar uma quantidade em partes iguais. Quando não divide exato, "
        "sobra um resto menor que o divisor.",
        "Exemplo: 17 ÷ 5 = 3 com resto 2, porque 5 × 3 = 15 e 17 − 15 = 2.",
        2,
    )
    _exercicio(
        session, l, "Quanto é 17 ÷ 5? Dê o quociente e o resto.",
        "quociente 3, resto 2",
        "5 cabe em 17 três vezes (5×3=15) e sobram 2.",
        ordem=1,
    )

    t = _topico(
        session, ano4, "Frações iniciais",
        "Reconhecimento de frações como partes de um todo; frações equivalentes básicas.",
        3,
    )
    l = _licao(
        session, t, "Frações como partes de um todo",
        "Uma fração representa partes iguais de um todo. O denominador (embaixo) diz "
        "em quantas partes o todo foi dividido; o numerador (em cima) diz quantas "
        "partes estamos considerando.",
        "Exemplo: uma pizza dividida em 8 partes iguais; se você pega 3, a fração é 3/8.",
        1,
    )
    _exercicio(
        session, l, "Uma pizza é dividida em 8 partes iguais e você pega 3. Qual fração da pizza você pegou?",
        "3/8",
        "O todo foi dividido em 8 partes (denominador 8) e você pegou 3 (numerador 3).",
        ordem=1,
    )
    _exercicio(
        session, l, "Na fração 5/12, qual é o numerador e qual é o denominador?",
        "numerador 5, denominador 12",
        "Numerador fica em cima (5); denominador fica embaixo (12).",
        ordem=2,
    )

    t = _topico(
        session, ano4, "Grandezas e medidas",
        "Comprimento, massa, capacidade, tempo e dinheiro; conversões simples.",
        4,
    )
    l = _licao(
        session, t, "Unidades de comprimento",
        "Usamos centímetro (cm), decímetro (dm), metro (m) e quilômetro (km) para medir "
        "comprimento. 1 m = 100 cm e 1 km = 1000 m.",
        "Exemplo: 1 m = 100 cm, então 2 m = 200 cm.",
        1,
    )
    _exercicio(
        session, l, "Quantos centímetros têm 2 metros?",
        "200 cm",
        "1 metro = 100 centímetros; 2 metros = 2 × 100 = 200 cm.",
        ordem=1,
    )

    t = _topico(
        session, ano4, "Geometria",
        "Polígonos, perímetro e área por contagem de quadrados unitários.",
        5,
    )
    l = _licao(
        session, t, "Perímetro de polígonos",
        "O perímetro é o comprimento da borda de uma figura; soma-se o comprimento de "
        "todos os lados. A área pode ser estimada contando quadrados unitários dentro da figura.",
        "Exemplo: quadrado de lado 3 cm tem perímetro 3+3+3+3 = 12 cm.",
        1,
    )
    _exercicio(
        session, l, "Quanto mede o perímetro de um quadrado de lado 5 cm?",
        "20 cm",
        "Perímetro do quadrado = 4 × lado = 4 × 5 = 20 cm.",
        ordem=1,
    )

    # =====================================================================
    # 5º ANO
    # =====================================================================
    ano5 = _ano(session, "5º ano", "Ensino fundamental — 5º ano (MEC).")

    t = _topico(
        session, ano5, "Números naturais e decimais",
        "Operações com números grandes; introdução aos decimais (décimos, centésimos).",
        1,
    )
    l = _licao(
        session, t, "Números decimais no contexto do dinheiro",
        "O real é dividido em 100 centavos. Assim, R$ 3,45 tem 3 reais e 45 centavos; "
        "a vírgula separa a parte inteira da parte decimal (centavos).",
        "Exemplo: R$ 5,70 = 5 reais e 70 centavos.",
        1,
    )
    _exercicio(
        session, l, "Quanto é R$ 4,30 + R$ 2,70?",
        "R$ 7,00",
        "Some os reais (4+2=6) e os centavos (30+70=100 = 1 real). Total: 6 + 1 = R$ 7,00.",
        ordem=1,
    )

    t = _topico(
        session, ano5, "Frações",
        "Adição e subtração de frações com mesmo denominador; comparação e ordenação.",
        2,
    )
    l = _licao(
        session, t, "Somando frações com mesmo denominador",
        "Quando as frações têm o mesmo denominador, soma-se (ou subtrai-se) apenas os "
        "numeradores e mantém-se o denominador.",
        "Exemplo: 2/7 + 3/7 = (2+3)/7 = 5/7.",
        1,
    )
    _exercicio(
        session, l, "Quanto é 2/7 + 3/7?",
        "5/7",
        "Mesmo denominador (7); some os numeradores: 2+3=5. Resultado: 5/7.",
        ordem=1,
    )

    # =====================================================================
    # 6º ANO
    # =====================================================================
    ano6 = _ano(session, "6º ano", "Ensino fundamental — 6º ano (MEC).")

    t = _topico(
        session, ano6, "Números racionais (frações e decimais)",
        "Quatro operações com frações; MDC e MMC; simplificação de frações.",
        1,
    )
    l = _licao(
        session, t, "Simplificação de frações com MDC",
        "Uma fração está simplificada quando numerador e denominador não têm fatores "
        "comuns além de 1. Divida ambos pelo MDC (máximo divisor comum).",
        "Exemplo: 12/18. MDC(12,18)=6. 12÷6=2 e 18÷6=3, então 12/18 = 2/3.",
        1,
    )
    _exercicio(
        session, l, "Simplifique a fração 12/18.",
        "2/3",
        "O MDC de 12 e 18 é 6; divida numerador e denominador por 6.",
        ordem=1,
    )

    t = _topico(
        session, ano6, "Números relativos (inteiros)",
        "Reta numérica, adição e subtração de positivos e negativos — ponto crítico: troca de sinal.",
        2,
    )
    l = _licao(
        session, t, "Adição e subtração de números relativos",
        "Ao mover um termo de lado em uma equação ou expressão, o sinal se inverte: "
        "positivo vira negativo e negativo vira positivo. Isso é essencial ao resolver equações.",
        "Exemplo: x − 5 = 3 ⟹ x = 3 + 5 (o −5 vira +5 ao passar de lado) ⟹ x = 8.",
        1,
    )
    _exercicio(
        session, l, "Ao passar o termo −4 de um lado para o outro da equação, como ele fica?",
        "+4",
        "Ao mudar de lado, o sinal se inverte: −4 passa a ser +4.",
        ordem=1,
    )
    _exercicio(
        session, l, "Quanto é −7 + 5?",
        "−2",
        "Na reta numérica, comece em −7 e ande 5 casas para a direita: chega em −2.",
        ordem=2,
    )

    # =====================================================================
    # 7º ANO
    # =====================================================================
    ano7 = _ano(session, "7º ano", "Ensino fundamental — 7º ano (MEC).")

    t = _topico(
        session, ano7, "Conjuntos e numeração",
        "Operações com conjuntos; numeração em diferentes bases (introdução).",
        1,
    )
    l = _licao(
        session, t, "União e interseção de conjuntos",
        "A união de dois conjuntos reúne todos os elementos de ambos (sem repetir). "
        "A interseção guarda apenas os elementos comuns aos dois.",
        "Exemplo: A={1,2,3} e B={3,4}; A∪B={1,2,3,4} e A∩B={3}.",
        1,
    )
    _exercicio(
        session, l, "Se A={1,2,3} e B={3,4}, qual é A ∩ B?",
        "{3}",
        "A interseção traz apenas o elemento comum a ambos os conjuntos: o 3.",
        ordem=1,
    )

    t = _topico(
        session, ano7, "Álgebra",
        "Linguagem algébrica, monômios e polinômios, operações com expressões algébricas.",
        2,
    )
    l = _licao(
        session, t, "Equações de 1º grau",
        "Uma equação de 1º grau tem a incógnita elevada a 1 (ex.: x/2 − 4/5 = 1/3 + x). "
        "Para resolvê-la, isole a incógnita de um lado: ao passar um termo de lado, o "
        "sinal se inverte. Quando há frações, multiplique toda a equação pelo MDC dos "
        "denominadores para eliminá-las e facilitar o cálculo.",
        "Exemplo: x/2 − 4/5 = 1/3 + x. MDC(2,5,3)=30. Multiplicando tudo por 30: "
        "15x − 24 = 10 + 30x. Passando termos: 15x − 30x = 10 + 24 ⟹ −15x = 34 ⟹ x = −34/15.",
        1,
    )
    _exercicio(
        session, l, "Resolva a equação de 1º grau: x/2 − 4/5 = 1/3 + x",
        "x = -34/15",
        "Multiplique a equação inteira pelo MDC dos denominadores (2, 5 e 3 = 30) para eliminar as frações, isole x e lembre: ao passar um termo de lado, o sinal se inverte.",
        ordem=1,
    )
    _exercicio(
        session, l, "Ao passar o termo −4/5 de um lado para o outro, como ele fica?",
        "+4/5",
        "Ao mudar de lado, o sinal se inverte: −4/5 passa a ser +4/5.",
        ordem=2,
    )

    l = _licao(
        session, t, "Expressões algébricas: monômios e polinômios",
        "Um monômio é uma expressão como 3x ou −5a²b. Um polinômio é a soma de monômios. "
        "Somam-se apenas termos semelhantes (mesma letra e mesmo expoente).",
        "Exemplo: 3x + 2x − x = (3+2−1)x = 4x.",
        2,
    )
    _exercicio(
        session, l, "Simplifique: 3x + 2x − x.",
        "4x",
        "São termos semelhantes (todos têm x); some os coeficientes: 3+2−1 = 4.",
        ordem=1,
    )

    t = _topico(
        session, ano7, "Funções",
        "Função do 1º grau, representação tabular e gráfica.",
        3,
    )
    l = _licao(
        session, t, "Função do 1º grau",
        "Uma função do 1º grau tem a forma y = ax + b, onde a é o coeficiente angular e b o linear. Cada x gera um único y.",
        "Exemplo: y = 2x + 1. Se x = 3, então y = 2×3 + 1 = 7.",
        1,
    )
    _exercicio(
        session, l, "Para y = 2x + 1, quanto vale y quando x = 3?",
        "7",
        "Substitua x por 3: y = 2×3 + 1 = 6 + 1 = 7.",
        ordem=1,
    )

    session.commit()
