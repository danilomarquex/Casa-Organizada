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
    db.execute(
        "INSERT INTO usuarios (nome, email, senha_hash, perfil) VALUES (?, ?, ?, ?)",
        ("Coordenador Teste", "coordenador@casaorganizada.org", generate_password_hash("123456"), "coordenador")
    )
    db.execute(
        "INSERT INTO usuarios (nome, email, senha_hash, perfil) VALUES (?, ?, ?, ?)",
        ("Voluntario Teste", "voluntario@casaorganizada.org", generate_password_hash("123456"), "voluntario")
    )
    dizimistas = [
        ("0001", "Maria da Silva", "1980-05-12", "Rua das Flores", "123", "Centro", "Área Central", "(83) 99999-0001", "Professora", "Ativo", "Casado(a)", "Não", "2005-08-20", "José da Silva", "1978-02-10", "Sim", "Ficha fictícia"),
        ("0002", "João Pereira", "1975-11-03", "Rua do Sol", "45", "Bairro Novo", "Área Norte", "(83) 99999-0002", "Comerciante", "Ativo", "Casado(a)", "Sim", "2000-04-15", "Ana Pereira", "1977-07-22", "Não", ""),
        ("0003", "Ana Souza", "1990-02-18", "Av. Principal", "10", "São José", "Área Sul", "(83) 99999-0003", "Autônoma", "Ativo", "Solteiro(a)", "Não", "", "", "", "Sim", ""),
        ("0004", "Carlos Gomes", "1968-09-07", "Rua A", "7", "Centro", "Área Central", "(83) 99999-0004", "Aposentado", "Inativo", "Casado(a)", "Não", "1990-10-10", "Rita Gomes", "1970-03-30", "Não", ""),
        ("0005", "Fernanda Alves", "1985-12-01", "Rua B", "99", "Esperança", "Área Leste", "(83) 99999-0005", "Enfermeira", "Ativo", "Solteiro(a)", "Não", "", "", "", "Sim", ""),
    ]
    for d in dizimistas:
        db.execute(
            """INSERT INTO dizimistas
               (ficha_numero, nome, nascimento, endereco, numero, bairro, area_comunidade, contato, profissao,
                ativo, estado_civil, no_religioso, data_casamento, nome_esposo, nascimento_esposo, participa_pastoral, observacoes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            d
        )
    contribuicoes = [
        (1, 1, 2026, 12, "R$ 50,00", "Contribuição mensal"),
        (2, 2, 2026, 12, "R$ 30,00", ""),
        (3, 1, 2026, 12, "R$ 20,00", ""),
        (4, 2, 2026, 12, "R$ 100,00", ""),
        (5, 1, 2026, 12, "R$ 40,00", ""),
        (1, 1, 2026, 11, "R$ 50,00", ""),
        (2, 2, 2026, 11, "R$ 30,00", ""),
        (3, 2, 2026, 11, "R$ 20,00", ""),
        (4, 1, 2026, 11, "R$ 100,00", ""),
        (1, 2, 2026, 10, "R$ 50,00", ""),
        (2, 1, 2026, 10, "R$ 30,00", ""),
        (5, 2, 2026, 10, "R$ 40,00", ""),
    ]
    for c in contribuicoes:
        db.execute(
            "INSERT INTO contribuicoes (dizimista_id, usuario_id, ano, mes, valor, observacoes) VALUES (?, ?, ?, ?, ?, ?)",
            c
        )
    db.commit()


def ensure_db():
    with app.app_context():
        db = get_db()
        init_db()
        seed_db()
        db = g.pop('db', None)
        if db is not None:
            db.close()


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
    total_dizimistas = db.execute("SELECT COUNT(*) as c FROM dizimistas").fetchone()['c']
    hoje = date.today()
    total_contrib_ano = db.execute(
        "SELECT COUNT(*) as c FROM contribuicoes WHERE ano = ?",
        (hoje.year,)
    ).fetchone()['c']
    return render_template('painel.html', total_dizimistas=total_dizimistas, total_contrib_ano=total_contrib_ano, ano_atual=hoje.year)


@app.route('/dizimistas')
@login_required
def dizimistas():
    db = get_db()
    q = (request.args.get('q') or '').strip()
    if q:
        rows = db.execute(
            "SELECT * FROM dizimistas WHERE nome LIKE ? ORDER BY nome",
            ('%' + q + '%',)
        ).fetchall()
    else:
        rows = db.execute("SELECT * FROM dizimistas ORDER BY nome").fetchall()
    return render_template('dizimistas.html', dizimistas=rows, q=q)


def _coletar_dizimista_form():
    campos = ['ficha_numero', 'nome', 'nascimento', 'endereco', 'numero', 'bairro', 'area_comunidade',
              'contato', 'profissao', 'ativo', 'estado_civil', 'no_religioso', 'data_casamento',
              'nome_esposo', 'nascimento_esposo', 'participa_pastoral', 'observacoes']
    return {c: (request.form.get(c) or '').strip() for c in campos}


ESTADOS_CIVIS = ['Solteiro(a)', 'Casado(a)', 'Outro']
SIM_NAO = ['Sim', 'Não']
ATIVO_INATIVO = ['Ativo', 'Inativo']


@app.route('/dizimistas/novo', methods=['GET', 'POST'])
@login_required
def dizimista_novo():
    if request.method == 'POST':
        check_csrf()
        dados = _coletar_dizimista_form()
        erros = []
        if not dados['nome']:
            erros.append('Informe o nome do dizimista.')
        if erros:
            for e in erros:
                flash(e, 'erro')
            return render_template('dizimista_form.html', acao='Novo', dizimista=None,
                                   form=dados, estados_civis=ESTADOS_CIVIS, sim_nao=SIM_NAO, ativo_inativo=ATIVO_INATIVO)
        db = get_db()
        db.execute(
            """INSERT INTO dizimistas
               (ficha_numero, nome, nascimento, endereco, numero, bairro, area_comunidade, contato, profissao,
                ativo, estado_civil, no_religioso, data_casamento, nome_esposo, nascimento_esposo, participa_pastoral, observacoes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (dados['ficha_numero'] or None, dados['nome'], dados['nascimento'] or None,
             dados['endereco'] or None, dados['numero'] or None, dados['bairro'] or None,
             dados['area_comunidade'] or None, dados['contato'] or None, dados['profissao'] or None,
             dados['ativo'] or None, dados['estado_civil'] or None, dados['no_religioso'] or None,
             dados['data_casamento'] or None, dados['nome_esposo'] or None, dados['nascimento_esposo'] or None,
             dados['participa_pastoral'] or None, dados['observacoes'] or None)
        )
        db.commit()
        flash('Dizimista cadastrado com sucesso.', 'sucesso')
        return redirect(url_for('dizimistas'))
    return render_template('dizimista_form.html', acao='Novo', dizimista=None,
                           form=None, estados_civis=ESTADOS_CIVIS, sim_nao=SIM_NAO, ativo_inativo=ATIVO_INATIVO)


@app.route('/dizimistas/<int:did>/editar', methods=['GET', 'POST'])
@coordenador_required
def dizimista_editar(did):
    db = get_db()
    diz = db.execute("SELECT * FROM dizimistas WHERE id = ?", (did,)).fetchone()
    if not diz:
        abort(404)
    if request.method == 'POST':
        check_csrf()
        dados = _coletar_dizimista_form()
        erros = []
        if not dados['nome']:
            erros.append('Informe o nome do dizimista.')
        if erros:
            for e in erros:
                flash(e, 'erro')
            return render_template('dizimista_form.html', acao='Editar', dizimista=diz,
                                   form=dados, estados_civis=ESTADOS_CIVIS, sim_nao=SIM_NAO, ativo_inativo=ATIVO_INATIVO)
        db.execute(
            """UPDATE dizimistas SET
               ficha_numero=?, nome=?, nascimento=?, endereco=?, numero=?, bairro=?, area_comunidade=?,
               contato=?, profissao=?, ativo=?, estado_civil=?, no_religioso=?, data_casamento=?,
               nome_esposo=?, nascimento_esposo=?, participa_pastoral=?, observacoes=?
               WHERE id=?""",
            (dados['ficha_numero'] or None, dados['nome'], dados['nascimento'] or None,
             dados['endereco'] or None, dados['numero'] or None, dados['bairro'] or None,
             dados['area_comunidade'] or None, dados['contato'] or None, dados['profissao'] or None,
             dados['ativo'] or None, dados['estado_civil'] or None, dados['no_religioso'] or None,
             dados['data_casamento'] or None, dados['nome_esposo'] or None, dados['nascimento_esposo'] or None,
             dados['participa_pastoral'] or None, dados['observacoes'] or None, did)
        )
        db.commit()
        flash('Dizimista atualizado com sucesso.', 'sucesso')
        return redirect(url_for('dizimistas'))
    return render_template('dizimista_form.html', acao='Editar', dizimista=diz,
                           form=None, estados_civis=ESTADOS_CIVIS, sim_nao=SIM_NAO, ativo_inativo=ATIVO_INATIVO)


MESES_ABREV = ['Jan.', 'Fev.', 'Mar.', 'Abr.', 'Mai.', 'Jun.',
               'Jul.', 'Ago.', 'Set.', 'Out.', 'Nov.', 'Dez.', '13º']


@app.route('/dizimistas/<int:did>/contribuicoes/nova', methods=['GET', 'POST'])
@login_required
def contribuicao_nova(did):
    db = get_db()
    diz = db.execute("SELECT * FROM dizimistas WHERE id = ?", (did,)).fetchone()
    if not diz:
        abort(404)
    ano_atual = date.today().year
    anos = sorted({ano_atual, ano_atual + 1, ano_atual - 1} |
                  {r['ano'] for r in db.execute("SELECT DISTINCT ano FROM contribuicoes").fetchall()})
    if request.method == 'POST':
        check_csrf()
        ano_raw = (request.form.get('ano') or '').strip()
        mes_raw = (request.form.get('mes') or '').strip()
        valor = (request.form.get('valor') or '').strip()
        observacoes = (request.form.get('observacoes') or '').strip()
        erros = []
        try:
            ano = int(ano_raw)
        except ValueError:
            erros.append('Informe um ano válido.')
            ano = ano_atual
        try:
            mes = int(mes_raw)
        except ValueError:
            erros.append('Informe um mês válido.')
            mes = 1
        if mes < 1 or mes > 13:
            erros.append('Mês deve estar entre 1 e 13.')
        if erros:
            for e in erros:
                flash(e, 'erro')
            return render_template('contribuicao_form.html', dizimista=diz, meses=MESES_ABREV,
                                   anos=anos,
                                   form={'ano': ano_raw, 'mes': mes_raw, 'valor': valor, 'observacoes': observacoes})
        db.execute(
            "INSERT INTO contribuicoes (dizimista_id, usuario_id, ano, mes, valor, observacoes) VALUES (?, ?, ?, ?, ?, ?)",
            (did, session['user_id'], ano, mes, valor or None, observacoes or None)
        )
        db.commit()
        flash('Contribuição registrada com sucesso.', 'sucesso')
        return redirect(url_for('historico_dizimista', did=did, ano=ano))
    return render_template('contribuicao_form.html', dizimista=diz, meses=MESES_ABREV,
                           anos=anos, form=None)


@app.route('/dizimistas/<int:did>/historico')
@login_required
def historico_dizimista(did):
    db = get_db()
    diz = db.execute("SELECT * FROM dizimistas WHERE id = ?", (did,)).fetchone()
    if not diz:
        abort(404)
    try:
        ano = int(request.args.get('ano') or date.today().year)
    except ValueError:
        ano = date.today().year
    contribs = db.execute(
        """SELECT c.*, u.nome as usuario_nome
           FROM contribuicoes c
           JOIN usuarios u ON u.id = c.usuario_id
           WHERE c.dizimista_id = ? AND c.ano = ?
           ORDER BY c.mes, c.id""",
        (did, ano)
    ).fetchall()
    grade = {c['mes']: c for c in contribs}
    anos_disponiveis = [r['ano'] for r in db.execute(
        "SELECT DISTINCT ano FROM contribuicoes WHERE dizimista_id = ? ORDER BY ano DESC", (did,)).fetchall()]
    if ano not in anos_disponiveis:
        anos_disponiveis = [ano] + anos_disponiveis
    return render_template('historico_dizimista.html', dizimista=diz, contribuicoes=contribs,
                           grade=grade, ano=ano, meses=MESES_ABREV, anos_disponiveis=anos_disponiveis)


@app.route('/relatorio', methods=['GET', 'POST'])
@coordenador_required
def relatorio():
    db = get_db()
    mes = (request.args.get('mes') or request.form.get('mes') or date.today().strftime('%Y-%m')).strip()
    try:
        datetime.strptime(mes, '%Y-%m')
    except ValueError:
        mes = date.today().strftime('%Y-%m')
    ano, mes_num = map(int, mes.split('-'))
    total_contrib = db.execute(
        "SELECT COUNT(*) as c FROM contribuicoes WHERE ano = ? AND mes = ?",
        (ano, mes_num)
    ).fetchone()['c']
    dizimistas_registrados = db.execute(
        "SELECT COUNT(DISTINCT dizimista_id) as c FROM contribuicoes WHERE ano = ? AND mes = ?",
        (ano, mes_num)
    ).fetchone()['c']
    por_mes = db.execute(
        "SELECT mes, COUNT(*) as c FROM contribuicoes WHERE ano = ? GROUP BY mes ORDER BY mes",
        (ano,)
    ).fetchall()
    return render_template('relatorio.html', mes=mes, total_contrib=total_contrib,
                           dizimistas_registrados=dizimistas_registrados, por_mes=por_mes,
                           meses=MESES_ABREV)


@app.errorhandler(403)
def forbidden(e):
    return render_template('403.html'), 403


if __name__ == '__main__':
    ensure_db()
    app.run(debug=False, host='127.0.0.1', port=5000)
