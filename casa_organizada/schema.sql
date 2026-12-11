CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    senha_hash TEXT NOT NULL,
    perfil TEXT NOT NULL CHECK (perfil IN ('coordenador', 'voluntario')),
    criado_em TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS dizimistas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ficha_numero TEXT,
    nome TEXT NOT NULL,
    nascimento TEXT,
    endereco TEXT,
    numero TEXT,
    bairro TEXT,
    area_comunidade TEXT,
    contato TEXT,
    profissao TEXT,
    ativo TEXT CHECK (ativo IN ('Ativo', 'Inativo')),
    estado_civil TEXT CHECK (estado_civil IN ('Solteiro(a)', 'Casado(a)', 'Outro')),
    no_religioso TEXT CHECK (no_religioso IN ('Sim', 'Não')),
    data_casamento TEXT,
    nome_esposo TEXT,
    nascimento_esposo TEXT,
    participa_pastoral TEXT CHECK (participa_pastoral IN ('Sim', 'Não')),
    observacoes TEXT,
    criado_em TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_dizimistas_nome ON dizimistas(nome);

CREATE TABLE IF NOT EXISTS contribuicoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dizimista_id INTEGER NOT NULL,
    usuario_id INTEGER NOT NULL,
    ano INTEGER NOT NULL,
    mes INTEGER NOT NULL CHECK (mes BETWEEN 1 AND 13),
    valor TEXT,
    observacoes TEXT,
    criado_em TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (dizimista_id) REFERENCES dizimistas(id) ON DELETE CASCADE,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
);

CREATE INDEX IF NOT EXISTS idx_contribuicoes_dizimista_id ON contribuicoes(dizimista_id);
CREATE INDEX IF NOT EXISTS idx_contribuicoes_ano_mes ON contribuicoes(ano, mes);
