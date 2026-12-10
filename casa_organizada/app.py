import os
import sqlite3
from datetime import date, datetime
from functools import wraps
from flask import (
    Flask, g, render_template, request, redirect, url_for,
    session, flash, abort
)
from werkzeug.security import generate_password_hash, check_password_hash
import secrets

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, 'casa_organizada.db')
SCHEMA_PATH = os.path.join(BASE_DIR, 'schema.sql')

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-me')


def get_db():
    if 'db' not in g:
        conn = sqlite3.connect(DATABASE)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        g.db = conn
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    with open(SCHEMA_PATH, 'r', encoding='utf-8') as f:
        db.executescript(f.read())
    db.commit()


def seed_db():
    db = get_db()
    cur = db.execute("SELECT COUNT(*) as c FROM usuarios")
    if cur.fetchone()['c'] > 0:
        return
    # users
    db.execute(
        "INSERT INTO usuarios (nome, email, senha_hash, perfil) VALUES (?, ?, ?, ?)",
        ("Coordenador Teste", "coordenador@casaorganizada.org", generate_password_hash("123456"), "coordenador")
    )
    db.execute(
        "INSERT INTO usuarios (nome, email, senha_hash, perfil) VALUES (?, ?, ?, ?)",
        ("Voluntario Teste", "voluntario@casaorganizada.org", generate_password_hash("123456"), "voluntario")
    )
    # families
    familias = [
        ("Maria Silva", "(83) 99999-0001", "Centro", 4, "Família em acompanhamento"),
        ("João Santos", "(83) 99999-0002", "Bairro Novo", 3, ""),
        ("Ana Oliveira", "(83) 99999-0003", "São José", 2, "Precisa de cesta básica"),
        ("Carlos Pereira", "(83) 99999-0004", "Centro", 5, ""),
        ("Fernanda Lima", "(83) 99999-0005", "Esperança", 1, "Atendimento prioritário"),
    ]
    for fml in familias:
        db.execute(
            "INSERT INTO familias (responsavel, contato, bairro, num_membros, observacoes) VALUES (?, ?, ?, ?, ?)",
            fml
        )
    # atendimentos (12)
    atendimentos = [
        (1, 2, "2026-12-01", "Cesta básica", "Arroz, feijão, macarrão", 1),
        (2, 2, "2026-12-02", "Roupa", "Camisas e calças infantis", 3),
        (3, 1, "2026-12-03", "Higiene", "Sabonete, pasta de dente", 2),
        (4, 2, "2026-12-04", "Cesta básica", "Cesta completa", 1),
        (5, 1, "2026-12-05", "Orientação", "Encaminhamento para serviço social", 1),
        (1, 1, "2026-11-20", "Cesta básica", "Arroz e feijão", 1),
        (2, 2, "2026-11-21", "Higiene", "Itens de higiene pessoal", 1),
        (3, 2, "2026-11-22", "Roupa", "Cobertores", 2),
        (4, 1, "2026-11-23", "Cesta básica", "Cesta básica", 1),
        (5, 2, "2026-11-24", "Outros", "Vale-transporte", 2),
        (1, 2, "2026-12-06", "Higiene", "Kit higiene", 1),
        (2, 1, "2026-12-06", "Cesta básica", "Cesta básica", 1),
    ]
    for a in atendimentos:
        db.execute(
            "INSERT INTO atendimentos (familia_id, usuario_id, data, tipo, itens, quantidade) VALUES (?, ?, ?, ?, ?, ?)",
            a
        )
    db.commit()


def ensure_db():
    try:
        db = get_db()
    except RuntimeError:
        with app.app_context():
            db = get_db()
            init_db()
            seed_db()
            db = g.pop('db', None)
            if db is not None:
                db.close()
        return
    init_db()
    seed_db()


@app.before_request
def before_request():
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(16)


def csrf_token():
    return session.get('csrf_token', '')


app.jinja_env.globals['csrf_token'] = csrf_token


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated


def coordenador_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if session.get('perfil') != 'coordenador':
            abort(403)
        return f(*args, **kwargs)
    return decorated


def check_csrf():
    token_form = request.form.get('csrf_token', '')
    token_session = session.get('csrf_token', '')
    if not token_form or token_form != token_session:
        abort(400)


@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('painel'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        check_csrf()
        email = (request.form.get('email') or '').strip()
        senha = request.form.get('senha') or ''
        if not email or not senha:
            flash('Informe e-mail e senha.', 'erro')
            return render_template('login.html')
        db = get_db()
        user = db.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user['senha_hash'], senha):
            session['user_id'] = user['id']
            session['user_nome'] = user['nome']
            session['perfil'] = user['perfil']
            return redirect(url_for('painel'))
        flash('E-mail ou senha inválidos.', 'erro')
    return render_template('login.html')


@app.route('/logout', methods=['POST'])
@login_required
def logout():
    check_csrf()
    session.clear()
    return redirect(url_for('login'))


@app.route('/painel')
@login_required
def painel():
    db = get_db()
    total_familias = db.execute("SELECT COUNT(*) as c FROM familias").fetchone()['c']
    mes_atual = date.today().strftime('%Y-%m')
    total_atend_mes = db.execute(
        "SELECT COUNT(*) as c FROM atendimentos WHERE data LIKE ?",
        (mes_atual + '%',)
    ).fetchone()['c']
    return render_template('painel.html', total_familias=total_familias, total_atend_mes=total_atend_mes, mes_atual=mes_atual)


@app.route('/familias')
@login_required
def familias():
    db = get_db()
    q = (request.args.get('q') or '').strip()
    if q:
        rows = db.execute(
            "SELECT * FROM familias WHERE responsavel LIKE ? ORDER BY responsavel",
            ('%' + q + '%',)
        ).fetchall()
    else:
        rows = db.execute("SELECT * FROM familias ORDER BY responsavel").fetchall()
    return render_template('familias.html', familias=rows, q=q)


TIPOS_ATENDIMENTO = ['Cesta básica', 'Roupas', 'Higiene', 'Outros']


@app.route('/familias/nova', methods=['GET', 'POST'])
@login_required
def familia_nova():
    if request.method == 'POST':
        check_csrf()
        responsavel = (request.form.get('responsavel') or '').strip()
        contato = (request.form.get('contato') or '').strip()
        bairro = (request.form.get('bairro') or '').strip()
        num_membros_raw = (request.form.get('num_membros') or '').strip()
        observacoes = (request.form.get('observacoes') or '').strip()
        erros = []
        if not responsavel:
            erros.append('Informe o nome do responsável.')
        try:
            num_membros = int(num_membros_raw) if num_membros_raw else 1
        except ValueError:
            num_membros = 0
        if num_membros < 1:
            erros.append('Número de membros deve ser pelo menos 1.')
        if erros:
            for e in erros:
                flash(e, 'erro')
            return render_template('familia_form.html', acao='Nova', familia=None,
                                   form={'responsavel': responsavel, 'contato': contato, 'bairro': bairro, 'num_membros': num_membros_raw or '1', 'observacoes': observacoes})
        db = get_db()
        db.execute(
            "INSERT INTO familias (responsavel, contato, bairro, num_membros, observacoes) VALUES (?, ?, ?, ?, ?)",
            (responsavel, contato or None, bairro or None, num_membros, observacoes or None)
        )
        db.commit()
        flash('Família cadastrada com sucesso.', 'sucesso')
        return redirect(url_for('familias'))
    return render_template('familia_form.html', acao='Nova', familia=None, form=None)


@app.route('/familias/<int:fid>/editar', methods=['GET', 'POST'])
@coordenador_required
def familia_editar(fid):
    db = get_db()
    fam = db.execute("SELECT * FROM familias WHERE id = ?", (fid,)).fetchone()
    if not fam:
        abort(404)
    if request.method == 'POST':
        check_csrf()
        responsavel = (request.form.get('responsavel') or '').strip()
        contato = (request.form.get('contato') or '').strip()
        bairro = (request.form.get('bairro') or '').strip()
        num_membros_raw = (request.form.get('num_membros') or '').strip()
        observacoes = (request.form.get('observacoes') or '').strip()
        erros = []
        if not responsavel:
            erros.append('Informe o nome do responsável.')
        try:
            num_membros = int(num_membros_raw) if num_membros_raw else 1
        except ValueError:
            num_membros = 0
        if num_membros < 1:
            erros.append('Número de membros deve ser pelo menos 1.')
        if erros:
            for e in erros:
                flash(e, 'erro')
            return render_template('familia_form.html', acao='Editar', familia=fam,
                                   form={'responsavel': responsavel, 'contato': contato, 'bairro': bairro, 'num_membros': num_membros_raw or '1', 'observacoes': observacoes})
        db.execute(
            "UPDATE familias SET responsavel=?, contato=?, bairro=?, num_membros=?, observacoes=? WHERE id=?",
            (responsavel, contato or None, bairro or None, num_membros, observacoes or None, fid)
        )
        db.commit()
        flash('Família atualizada com sucesso.', 'sucesso')
        return redirect(url_for('familias'))
    return render_template('familia_form.html', acao='Editar', familia=fam, form=None)


@app.route('/familias/<int:fid>/atendimentos/novo', methods=['GET', 'POST'])
@login_required
def atendimento_novo(fid):
    db = get_db()
    fam = db.execute("SELECT * FROM familias WHERE id = ?", (fid,)).fetchone()
    if not fam:
        abort(404)
    if request.method == 'POST':
        check_csrf()
        data_at = (request.form.get('data') or '').strip()
        tipo = (request.form.get('tipo') or '').strip()
        itens = (request.form.get('itens') or '').strip()
        quantidade_raw = (request.form.get('quantidade') or '').strip()
        erros = []
        if not data_at:
            erros.append('Informe a data do atendimento.')
        else:
            try:
                datetime.strptime(data_at, '%Y-%m-%d')
            except ValueError:
                erros.append('Informe uma data válida (AAAA-MM-DD).')
        if not tipo:
            erros.append('Informe o tipo de atendimento.')
        elif tipo not in TIPOS_ATENDIMENTO:
            erros.append('Selecione um tipo de atendimento válido.')
        try:
            quantidade = int(quantidade_raw) if quantidade_raw else 1
        except ValueError:
            quantidade = 0
        if quantidade < 1:
            erros.append('Quantidade deve ser pelo menos 1.')
        if erros:
            for e in erros:
                flash(e, 'erro')
            return render_template('atendimento_form.html', familia=fam, tipos=TIPOS_ATENDIMENTO,
                                   form={'data': data_at, 'tipo': tipo, 'itens': itens, 'quantidade': quantidade_raw or '1'})
        db.execute(
            "INSERT INTO atendimentos (familia_id, usuario_id, data, tipo, itens, quantidade) VALUES (?, ?, ?, ?, ?, ?)",
            (fid, session['user_id'], data_at, tipo, itens or None, quantidade)
        )
        db.commit()
        flash('Atendimento registrado com sucesso.', 'sucesso')
        return redirect(url_for('historico', fid=fid))
    return render_template('atendimento_form.html', familia=fam, tipos=TIPOS_ATENDIMENTO, form=None)


@app.route('/familias/<int:fid>/historico')
@login_required
def historico(fid):
    db = get_db()
    fam = db.execute("SELECT * FROM familias WHERE id = ?", (fid,)).fetchone()
    if not fam:
        abort(404)
    atts = db.execute(
        """SELECT a.*, u.nome as usuario_nome
           FROM atendimentos a
           JOIN usuarios u ON u.id = a.usuario_id
           WHERE a.familia_id = ?
           ORDER BY a.data DESC, a.id DESC""",
        (fid,)
    ).fetchall()
    return render_template('historico.html', familia=fam, atendimentos=atts)


@app.route('/relatorio', methods=['GET', 'POST'])
@coordenador_required
def relatorio():
    db = get_db()
    mes = (request.args.get('mes') or request.form.get('mes') or date.today().strftime('%Y-%m')).strip()
    # validate mes
    try:
        datetime.strptime(mes, '%Y-%m')
    except ValueError:
        mes = date.today().strftime('%Y-%m')
    total_atend = db.execute(
        "SELECT COUNT(*) as c FROM atendimentos WHERE data LIKE ?",
        (mes + '%',)
    ).fetchone()['c']
    familias_atend = db.execute(
        "SELECT COUNT(DISTINCT familia_id) as c FROM atendimentos WHERE data LIKE ?",
        (mes + '%',)
    ).fetchone()['c']
    por_tipo = db.execute(
        "SELECT tipo, COUNT(*) as c, SUM(quantidade) as qtd FROM atendimentos WHERE data LIKE ? GROUP BY tipo ORDER BY tipo",
        (mes + '%',)
    ).fetchall()
    return render_template('relatorio.html', mes=mes, total_atend=total_atend, familias_atend=familias_atend, por_tipo=por_tipo)


@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403


if __name__ == '__main__':
    ensure_db()
    app.run(debug=False, host='127.0.0.1', port=5000)
