# Casa Organizada

Sistema web responsivo para a Comunidade Medianeira de Todas as graças cadastrarem famílias atendidas e registrarem doações/atendimentos. Desenvolvido com **Python 3 + Flask + SQLite (sqlite3) + Jinja2 + CSS puro**.

## Requisitos
- Python 3.x
- pip

## Instalação
```bash
cd casa_organizada
pip install -r requirements.txt
```

## Execução
```bash
python app.py
```
Acesse: http://127.0.0.1:5000

Na primeira execução, o banco `casa_organizada.db` é criado automaticamente (a partir de `schema.sql`) e populado com dados fictícios (seed).

### Variável de ambiente (opcional)
- `SECRET_KEY`: chave secreta do Flask. Se não definida, usa um valor padrão apenas para desenvolvimento.

Exemplo (PowerShell):
```powershell
$env:SECRET_KEY="uma-chave-segura"; python app.py
```

## Usuários fictícios de teste
- Coordenador: `coordenador@casaorganizada.org` / `123456`
- Voluntário: `voluntario@casaorganizada.org` / `123456`

## Funcionalidades
- Login e logout (rotas protegidas)
- Perfis: **coordenador** e **voluntário**
- Famílias: cadastrar, listar, buscar por responsável, editar (somente coordenador)
- Atendimentos vinculados à família e ao usuário logado; histórico por família (mais recente primeiro)
- Painel com total de famílias e atendimentos do mês
- Relatório mensal (somente coordenador): total de atendimentos, famílias atendidas e quantidade por tipo

## Testes (pytest)
```bash
cd casa_organizada
pytest
```

## Observações
- Dados de teste são fictícios.
- Consultas SQL são parametrizadas.
- Formulários POST usam token CSRF simples armazenado na sessão.