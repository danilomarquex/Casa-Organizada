# Sistema de Registro de Dizimistas

Sistema web para cadastro de dizimistas e registro mensal de contribuições, com login, perfis (coordenador e voluntário) e relatórios. Desenvolvido com **Python 3 + Flask + SQLite (sqlite3) + Jinja2 + CSS puro**.

## Contexto e mudança de escopo
Este projeto começou como uma proposta de controle de famílias atendidas e doações. Após conversa com um representante da instituição, o diagnóstico foi ajustado: a necessidade real é organizar o cadastro de dizimistas e o registro mensal de contribuições. O sistema foi adaptado para esse novo escopo, mantendo autenticação, perfis, busca, histórico e relatórios. Por precaução e respeito à LGPD, o repositório não identifica a instituição nem utiliza dados reais.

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

## Usuários fictícios de teste
- Coordenador: `coordenador@casaorganizada.org` / `123456`
- Voluntário: `voluntario@casaorganizada.org` / `123456`

## Estrutura
- Ficha do dizimista: número da ficha, nome, nascimento, endereço/nº, bairro, área/comunidade, fone, profissão, ativo/inativo, estado civil, no religioso, data de casamento, nome/nascimento do esposo(a), participa de pastoral e observações.
- Contribuições: registradas por ano e mês (Jan–Dez e 13º), com valor e observações; a tela de histórico mostra a grade anual.

## Observações importantes
- **Dados fictícios**: todos os registros de teste são fictícios. Não utilize dados reais de terceiros sem autorização.
- **LGPD**: informações pessoais e financeiras são sensíveis. Mantenha o uso restrito e responsável.
- Não há identificação de instituição/comunidade neste repositório por precaução.

## Testes
```bash
cd casa_organizada
pytest
```