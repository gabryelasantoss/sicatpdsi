from datetime import datetime

from flask import Blueprint, render_template, request, redirect, flash
from flask_login import login_required, current_user

from models import db, SessaoTutoria, Tutor, ProfessorOrientador


bp_tutoria = Blueprint('tutoria', __name__)


def _parse_datetime(valor):
    """Converte o valor de um input datetime-local para datetime."""
    if not valor:
        return None
    try:
        return datetime.fromisoformat(valor)
    except ValueError:
        return None


@bp_tutoria.route('/sessoes')
@login_required
def listar_sessoes():
    sessoes = SessaoTutoria.query.order_by(SessaoTutoria.horario_inicio).all()
    return render_template('sessao_tutoria_listar.html', sessoes=sessoes, tutores=Tutor.query.all())


@bp_tutoria.route('/sessoes/novo', methods=['GET', 'POST'])
@login_required
def criar_sessao():
    if current_user.funcao != 'tutor':
        flash('Acesso negado')
        return redirect('/painel')

    if request.method == 'GET':
        return render_template('sessao_tutoria_criar.html', orientadores=ProfessorOrientador.query.all())

    nova_sessao = SessaoTutoria(
        horario_inicio=_parse_datetime(request.form['horario_inicio']),
        horario_fim=_parse_datetime(request.form['horario_fim']),
        descricao=request.form['descricao'],
        tutor_id=current_user.id,
        professor_orientador_id=int(request.form['professor_orientador_id'])
    )
    db.session.add(nova_sessao)
    db.session.commit()

    flash('Sessão criada com sucesso!')
    return redirect('/sessoes')


@bp_tutoria.route('/sessoes/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_sessao(id):
    sessao = db.session.get(SessaoTutoria, id)
    if sessao is None or current_user.id != sessao.tutor_id:
        flash('Acesso negado')
        return redirect('/painel')

    if request.method == 'GET':
        return render_template('sessao_tutoria_editar.html', sessao=sessao)

    sessao.horario_inicio = _parse_datetime(request.form['horario_inicio'])
    sessao.horario_fim = _parse_datetime(request.form['horario_fim'])
    sessao.descricao = request.form['descricao']
    db.session.commit()

    flash('Sessão atualizada!')
    return redirect('/sessoes')


@bp_tutoria.route('/sessoes/delete/<int:id>', methods=['POST'])
@login_required
def deletar_sessao(id):
    sessao = db.session.get(SessaoTutoria, id)
    if sessao is None or current_user.id != sessao.tutor_id:
        flash('Acesso negado')
        return redirect('/painel')

    db.session.delete(sessao)
    db.session.commit()

    flash('Sessão deletada!')
    return redirect('/sessoes')


@bp_tutoria.route('/sessoes/agendar/<int:id>', methods=['POST'])
@login_required
def agendar_sessao(id):
    sessao = db.session.get(SessaoTutoria, id)
    if sessao is None or current_user.funcao != 'aluno':
        flash('Acesso negado')
        return redirect('/painel')

    if current_user in sessao.alunos:
        flash('Você já está inscrito')
        return redirect('/sessoes')

    sessao.alunos.append(current_user)
    db.session.commit()

    flash('Agendamento realizado!')
    return redirect('/sessoes')


@bp_tutoria.route('/sessoes/cancelar/<int:id>', methods=['POST'])
@login_required
def cancelar_sessao(id):
    sessao = db.session.get(SessaoTutoria, id)
    if sessao is None or current_user.funcao != 'aluno':
        flash('Acesso negado')
        return redirect('/painel')

    if current_user not in sessao.alunos:
        flash('Você não está inscrito')
        return redirect('/sessoes')

    sessao.alunos.remove(current_user)
    db.session.commit()

    flash('Agendamento cancelado!')
    return redirect('/sessoes')


@bp_tutoria.route('/sessoes/realizar/<int:id>', methods=['POST'])
@login_required
def realizar_sessao(id):
    sessao = db.session.get(SessaoTutoria, id)
    if sessao is None or current_user.id != sessao.tutor_id:
        flash('Acesso negado')
        return redirect('/painel')

    if not sessao.alunos:
        flash('Nenhum aluno inscrito nesta sessão.')
        return redirect('/sessoes')

    sessao.realizada = True
    db.session.commit()

    flash('Tutoria registrada como realizada!')
    return redirect('/sessoes')


@bp_tutoria.route('/tutores')
@login_required
def listar_tutores():
    tutores = Tutor.query.all()
    return render_template('tutores_listar.html', tutores=tutores)


@bp_tutoria.route('/sessoes/filtro')
@login_required
def sessoes_filtro():
    tutor_id = request.args.get('tutor')

    query = SessaoTutoria.query
    if tutor_id:
        query = query.filter_by(tutor_id=tutor_id)

    sessoes = query.order_by(SessaoTutoria.horario_inicio).all()
    return render_template('sessao_tutoria_listar.html', sessoes=sessoes, tutores=Tutor.query.all())
