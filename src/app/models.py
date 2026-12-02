from app.database import Base


class AnoEscolar(Base):
    """Tabela de anos escolares (4o, 5o, 6o, 7o ano).

    Task 2: preencher colunas e relacionamentos.
    """
    pass


class Topico(Base):
    """Tópicos de conteúdo por ano escolar.

    Task 2: preencher colunas e relacionamentos.
    """
    pass


class Licao(Base):
    """Lições didáticas por tópico.

    Task 2: preencher colunas e relacionamentos.
    """
    pass


class Exercicio(Base):
    """Exercícios de cada lição.

    Task 2: preencher colunas e relacionamentos.
    """
    pass


class Tentativa(Base):
    """Tentativas/respostas do aluno a um exercício.

    Task 2: preencher colunas e relacionamentos.
    """
    pass


class Andamento(Base):
    """Andamento do aluno por lição.

    Task 2: preencher colunas e relacionamentos.
    """
    pass
