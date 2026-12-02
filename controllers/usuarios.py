from flask import Blueprint, render_template, request, redirect, flash
from flask_login import login_user, logout_user, login_required, current_user

from utils import db, lm
from models import Usuario, Servidor, Aluno, Tutor, Professor, ProfessorOrientador

bp_usuarios = Blueprint('usuarios', __name__)

# Mapeia a função escolhida no cadastro para a classe correta do modelo
# polimórfico (cada função corresponde a uma tabela própria).
CLASSES_FUNCAO = {
    'servidor': Servidor,
    'aluno': Aluno,
    'tutor': Tutor,
    'professor': Professor,
    'professor_orientador': ProfessorOrientador,
}


@lm.user_loader
def load_user(id):
    return db.session.get(Usuario, int(id))


@bp_usuarios.route('/cadastro', methods=['GET', 'POST'])
def cadastro():
    if request.method == 'GET':
        return render_template('cadastro.html')

    funcao = request.form['funcao']
    classe = CLASSES_FUNCAO.get(funcao, Usuario)

    email = request.form['email'].strip().lower()

    if Usuario.query.filter_by(email=email).first():
        flash('Este e-mail já está cadastrado.')
        return redirect('/cadastro')

    usuario = classe(
        nome=request.form['nome'].strip(),
        telefone=request.form['tell'],
        email=email,
        funcao=funcao
    )
    usuario.set_senha(request.form['senha'])

    db.session.add(usuario)
    db.session.commit()

    flash('Dados cadastrados com sucesso')
    return redirect('/login')


@bp_usuarios.route('/autenticar', methods=['POST'])
def autenticar():
    email = (request.form.get('email') or '').strip().lower()
    senha = request.form.get('senha') or ''

    usuario = Usuario.query.filter_by(email=email).first()

    if usuario and usuario.verificar_senha(senha):
        login_user(usuario)
        return redirect('/painel')

    flash('Dados incorretos')
    return redirect('/login')


@bp_usuarios.route('/login')
def login():
    return render_template('login.html')


@bp_usuarios.route('/logoff')
@login_required
def logoff():
    logout_user()
    return redirect('/')


@bp_usuarios.route('/perfil', methods=['GET', 'POST'])
@login_required
def perfil():
    if request.method == 'POST':
        # Apenas o tutor informa a conta bancária.
        if current_user.funcao != 'tutor':
            flash('Acesso negado')
            return redirect('/perfil')

        current_user.conta_bancaria = (request.form.get('conta_bancaria') or '').strip()
        db.session.commit()
        flash('Conta bancária atualizada!')
        return redirect('/perfil')

    return render_template('perfil.html')


@bp_usuarios.route('/usuarios/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar(id):
    if current_user.funcao != 'servidor':
        return redirect('/acesso-negado')

    usuario = db.session.get(Usuario, id)
    if usuario is None:
        flash('Usuário não encontrado')
        return redirect('/painel')

    if request.method == 'GET':
        return render_template('usuarios_editar.html', usuario=usuario)

    usuario.nome = request.form['nome']
    usuario.email = request.form['email']
    usuario.telefone = request.form['tell']
    db.session.commit()

    flash('Usuário atualizado!')
    return redirect('/painel')


@bp_usuarios.route('/usuarios/delete/<int:id>', methods=['POST'])
@login_required
def delete(id):
    if current_user.funcao != 'servidor':
        return redirect('/acesso-negado')

    usuario = db.session.get(Usuario, id)
    if usuario is not None:
        db.session.delete(usuario)
        db.session.commit()
        flash('Usuário removido!')

    return redirect('/painel')
