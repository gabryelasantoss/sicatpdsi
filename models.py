from utils import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


# Tabelas associativas (relacionamentos N:N) -------------------------------
# Precisam ser declaradas antes das classes que as utilizam em `secondary`.

aluno_disciplina = db.Table(
    'aluno_disciplina',
    db.Column('aluno_id', db.Integer, db.ForeignKey('alunos.id'), primary_key=True),
    db.Column('disciplina_id', db.Integer, db.ForeignKey('disciplinas.id'), primary_key=True)
)

aluno_sessao_tutoria = db.Table(
    'aluno_sessao_tutoria',
    db.Column('aluno_id', db.Integer, db.ForeignKey('alunos.id'), primary_key=True),
    db.Column('sessao_tutoria_id', db.Integer, db.ForeignKey('sessoes_tutoria.id'), primary_key=True)
)

aluno_grupo_estudo = db.Table(
    'aluno_grupo_estudo',
    db.Column('aluno_id', db.Integer, db.ForeignKey('alunos.id'), primary_key=True),
    db.Column('grupo_estudo_id', db.Integer, db.ForeignKey('grupos_estudo.id'), primary_key=True)
)

professor_disciplina = db.Table(
    'professor_disciplina',
    db.Column('professor_id', db.Integer, db.ForeignKey('professores.id'), primary_key=True),
    db.Column('disciplina_id', db.Integer, db.ForeignKey('disciplinas.id'), primary_key=True)
)

professor_orientador_disciplina = db.Table(
    'professor_orientador_disciplina',
    db.Column('professor_orientador_id', db.Integer, db.ForeignKey('professoresOrientadores.id'), primary_key=True),
    db.Column('disciplina_id', db.Integer, db.ForeignKey('disciplinas.id'), primary_key=True)
)

tutor_servidor_etep = db.Table(
    'tutor_servidor_etep',
    db.Column('tutor_id', db.Integer, db.ForeignKey('tutores.id'), primary_key=True),
    db.Column('servidor_etep_id', db.Integer, db.ForeignKey('servidores.id'), primary_key=True)
)

servidor_etep_sessao_tutoria = db.Table(
    'servidor_etep_sessao_tutoria',
    db.Column('sessao_tutoria_id', db.Integer, db.ForeignKey('sessoes_tutoria.id'), primary_key=True),
    db.Column('servidor_etep_id', db.Integer, db.ForeignKey('servidores.id'), primary_key=True)
)


# Usuário (base da hierarquia) ---------------------------------------------

class Usuario(db.Model, UserMixin):
    __tablename__ = 'usuarios'

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100))
    senha = db.Column(db.String(255))
    telefone = db.Column(db.String(20))
    email = db.Column(db.String(100), unique=True)
    funcao = db.Column(db.String(100))

    __mapper_args__ = {
        'polymorphic_on': funcao,
        'polymorphic_identity': 'usuario'
    }

    def set_senha(self, senha):
        self.senha = generate_password_hash(senha)

    def verificar_senha(self, senha):
        if not self.senha:
            return False
        return check_password_hash(self.senha, senha)


# Servidor -----------------------------------------

class Servidor(Usuario):
    __tablename__ = 'servidores'

    id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': 'servidor'
    }


# Aluno -----------------------------------------

class Aluno(Usuario):
    __tablename__ = 'alunos'

    id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': 'aluno'
    }


# Tutor -----------------------------------------

class Tutor(Aluno):
    __tablename__ = 'tutores'

    id = db.Column(db.Integer, db.ForeignKey('alunos.id'), primary_key=True)
    conta_bancaria = db.Column(db.String(150))

    __mapper_args__ = {
        'polymorphic_identity': 'tutor'
    }


# Professor -----------------------------------------

class Professor(Usuario):
    __tablename__ = 'professores'

    id = db.Column(db.Integer, db.ForeignKey('usuarios.id'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': 'professor'
    }


# Professor Orientador -----------------------------------------

class ProfessorOrientador(Professor):
    __tablename__ = 'professoresOrientadores'

    id = db.Column(db.Integer, db.ForeignKey('professores.id'), primary_key=True)

    __mapper_args__ = {
        'polymorphic_identity': 'professor_orientador'
    }


# Disciplina -----------------------------------------

class Disciplina(db.Model):
    __tablename__ = 'disciplinas'

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100))


# Sessão de Tutoria -----------------------------------------

class SessaoTutoria(db.Model):
    __tablename__ = 'sessoes_tutoria'

    id = db.Column(db.Integer, primary_key=True)

    horario_inicio = db.Column(db.DateTime, nullable=False)
    horario_fim = db.Column(db.DateTime, nullable=False)
    descricao = db.Column(db.Text)
    realizada = db.Column(db.Boolean, default=False, nullable=False)

    tutor_id = db.Column(db.Integer, db.ForeignKey('tutores.id'), nullable=False)
    professor_orientador_id = db.Column(db.Integer, db.ForeignKey('professoresOrientadores.id'), nullable=False)

    tutor = db.relationship('Tutor', foreign_keys=[tutor_id])
    professor_orientador = db.relationship('ProfessorOrientador', foreign_keys=[professor_orientador_id])
    alunos = db.relationship('Aluno', secondary=aluno_sessao_tutoria, backref='sessoes')


# Grupo de Estudos -----------------------------------------

class GrupoEstudos(db.Model):
    __tablename__ = 'grupos_estudo'

    id = db.Column(db.Integer, primary_key=True)
    descricao = db.Column(db.Text)

    criador_id = db.Column(db.Integer, db.ForeignKey('alunos.id'), nullable=False)

    criador = db.relationship('Aluno', foreign_keys=[criador_id])
    alunos = db.relationship('Aluno', secondary=aluno_grupo_estudo, backref='grupos')
