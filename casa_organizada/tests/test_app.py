import os
import tempfile
import pytest

# ensure test db
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import app as app_module


@pytest.fixture
def client():
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    app_module.app.config['TESTING'] = True
    app_module.app.config['SECRET_KEY'] = 'test-secret'
    app_module.DATABASE = db_path

    with app_module.app.test_client() as client:
        with app_module.app.app_context():
            app_module.ensure_db()
        yield client

    os.close(db_fd)
    try:
        os.unlink(db_path)
    except Exception:
        pass


def login(client, email, senha):
    # get login page to set session/csrf
    rv = client.get('/login')
    assert rv.status_code == 200
    # extract csrf from response (simple parse)
    html = rv.data.decode('utf-8')
    # find csrf token
    token = None
    for part in html.split('name="csrf_token"'):
        if 'value="' in part:
            token = part.split('value="', 1)[1].split('"', 1)[0]
            break
    assert token is not None
    return client.post('/login', data={'email': email, 'senha': senha, 'csrf_token': token}, follow_redirects=True)


def test_login_valido(client):
    rv = login(client, 'coordenador@casaorganizada.org', '123456')
    assert rv.status_code == 200
    assert b'Painel' in rv.data


def test_login_invalido(client):
    rv = login(client, 'coordenador@casaorganizada.org', 'errada')
    assert rv.status_code == 200
    assert b'E-mail ou senha inv' in rv.data or b'inv' in rv.data


def get_csrf(client, path='/dizimistas/novo'):
    rv = client.get(path)
    html = rv.data.decode('utf-8')
    token = None
    for part in html.split('name="csrf_token"'):
        if 'value="' in part:
            token = part.split('value="', 1)[1].split('"', 1)[0]
            break
    return token


def test_cadastro_dizimista_campo_vazio(client):
    login(client, 'coordenador@casaorganizada.org', '123456')
    token = get_csrf(client, '/dizimistas/novo')
    rv = client.post('/dizimistas/novo', data={
        'csrf_token': token,
        'nome': '',
        'endereco': '',
        'bairro': '',
        'contato': '',
        'observacoes': ''
    }, follow_redirects=True)
    assert rv.status_code == 200
    assert b'Informe o nome' in rv.data


def test_busca_dizimistas(client):
    login(client, 'coordenador@casaorganizada.org', '123456')
    rv = client.get('/dizimistas?q=Maria', follow_redirects=True)
    assert rv.status_code == 200
    assert b'Maria' in rv.data


def test_edicao_dizimista(client):
    login(client, 'coordenador@casaorganizada.org', '123456')
    token = get_csrf(client, '/dizimistas/1/editar')
    rv = client.post('/dizimistas/1/editar', data={
        'csrf_token': token,
        'nome': 'Maria da Silva Editada',
        'endereco': 'Rua das Flores',
        'numero': '123',
        'bairro': 'Centro',
        'contato': '(83) 99999-0001',
        'ativo': 'Ativo',
        'estado_civil': 'Casado(a)',
        'no_religioso': 'Não',
        'participa_pastoral': 'Sim',
        'observacoes': 'ok'
    }, follow_redirects=True)
    assert rv.status_code == 200
    assert b'Maria da Silva Editada' in rv.data


def test_registro_contribuicao(client):
    login(client, 'voluntario@casaorganizada.org', '123456')
    token = get_csrf(client, '/dizimistas/1/contribuicoes/nova')
    rv = client.post('/dizimistas/1/contribuicoes/nova', data={
        'csrf_token': token,
        'ano': '2026',
        'mes': '4',
        'valor': 'R$ 10,00',
        'observacoes': ''
    }, follow_redirects=True)
    assert rv.status_code == 200
    assert b'10' in rv.data


def test_historico_dizimista(client):
    login(client, 'coordenador@casaorganizada.org', '123456')
    rv = client.get('/dizimistas/1/historico', follow_redirects=True)
    assert rv.status_code == 200
    assert b'Hist' in rv.data


def test_voluntario_pode_cadastrar_dizimista(client):
    login(client, 'voluntario@casaorganizada.org', '123456')
    token = get_csrf(client, '/dizimistas/novo')
    rv = client.post('/dizimistas/novo', data={
        'csrf_token': token,
        'nome': 'Dizimista Voluntario',
        'endereco': '',
        'bairro': '',
        'contato': '',
        'observacoes': ''
    }, follow_redirects=True)
    assert rv.status_code == 200
    assert 'Dizimista Voluntario'.encode('utf-8') in rv.data


def test_voluntario_nao_acessa_relatorio_403(client):
    login(client, 'voluntario@casaorganizada.org', '123456')
    rv = client.get('/relatorio')
    assert rv.status_code == 403


def test_relatorio_mes(client):
    login(client, 'coordenador@casaorganizada.org', '123456')
    rv = client.get('/relatorio?mes=2026-12', follow_redirects=True)
    assert rv.status_code == 200
    assert b'Relat' in rv.data  # Relatorio
