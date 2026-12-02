from flask import Flask, render_template, request
import os
from urllib.parse import quote_plus

from flask_login import login_required, current_user
from flask_migrate import Migrate

from utils import db, lm
from models import Usuario, Aluno, Tutor, SessaoTutoria
from controllers.usuarios import bp_usuarios
from controllers.tutoria import bp_tutoria
from controllers.grupo import bp_grupo

app = Flask(__name__)

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

# Banco de dados: usa DATABASE_URL se informado; senão monta a conexão MySQL
# a partir das variáveis DB_*; caso contrário usa um SQLite local.
db_url = os.getenv('DATABASE_URL')
if not db_url:
    db_host = os.getenv('DB_HOST')
    if db_host:
        db_port = os.getenv('DB_PORT')
        db_usuario = os.getenv('DB_USERNAME')
        db_senha = quote_plus(os.getenv('DB_PASSWORD') or '')
        db_mydb = os.getenv('DB_DATABASE')
        db_url = f"mysql+pymysql://{db_usuario}:{db_senha}@{db_host}:{db_port}/{db_mydb}"
    else:
        db_url = 'sqlite:///sicat.db'

app.config['SQLALCHEMY_DATABASE_URI'] = db_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
lm.init_app(app)
lm.login_view = 'usuarios.login'

migrate = Migrate(app, db)

app.register_blueprint(bp_usuarios)
app.register_blueprint(bp_tutoria)
app.register_blueprint(bp_grupo)

# No SQLite local as tabelas são criadas automaticamente a partir dos modelos.
if app.config['SQLALCHEMY_DATABASE_URI'].startswith('sqlite'):
    with app.app_context():
        db.create_all()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/painel')
@login_required
def painel():
    funcao = current_user.funcao

    if funcao == 'servidor':
        q = request.args.get('q', '', type=str)
        filtro = request.args.get('funcao', '')

        query = Usuario.query
        if q:
            query = query.filter(Usuario.nome.ilike(f'%{q}%'))
        if filtro:
            query = query.filter(Usuario.funcao == filtro)

        return render_template(
            'servidor.html',
            usuarios=query.all(),
            q=q,
            filtro=filtro,
            total_usuarios=Usuario.query.count(),
            total_tutores=Tutor.query.count(),
            total_alunos=Aluno.query.count(),
            total_sessoes=SessaoTutoria.query.count()
        )

    if funcao == 'professor_orientador':
        return render_template(
            'professor_orientador.html',
            minhas_sessoes=SessaoTutoria.query.filter_by(professor_orientador_id=current_user.id).count()
        )

    if funcao == 'professor':
        return render_template('professor.html')

    if funcao == 'tutor':
        return render_template(
            'tutor.html',
            minhas_sessoes=SessaoTutoria.query.filter_by(tutor_id=current_user.id).count()
        )

    return render_template(
        'aluno.html',
        sessoes_disponiveis=SessaoTutoria.query.count(),
        minhas_inscricoes=len(current_user.sessoes)
    )


@app.route('/acesso-negado')
def acesso_negado():
    return render_template('acesso_negado.html')


if __name__ == '__main__':
    app.run(debug=True)
