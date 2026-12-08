CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    senha_hash TEXT NOT NULL,
    perfil TEXT NOT NULL CHECK (perfil IN ('coordenador', 'voluntario')),
    criado_em TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS familias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    responsavel TEXT NOT NULL,
    contato TEXT,
    bairro TEXT,
    num_membros INTEGER NOT NULL DEFAULT 1 CHECK (num_membros >= 1),
    observacoes TEXT,
    criado_em TEXT DEFAULT (datetime('now'))
);

CREATE INDEX IF NOT EXISTS idx_familias_responsavel ON familias(responsavel);

CREATE TABLE IF NOT EXISTS atendimentos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    familia_id INTEGER NOT NULL,
    usuario_id INTEGER NOT NULL,
    data TEXT NOT NULL,
    tipo TEXT NOT NULL,
    itens TEXT,
    quantidade INTEGER NOT NULL DEFAULT 1 CHECK (quantidade >= 1),
    criado_em TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (familia_id) REFERENCES familias(id) ON DELETE CASCADE,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
);

CREATE INDEX IF NOT EXISTS idx_atendimentos_familia_id ON atendimentos(familia_id);
CREATE INDEX IF NOT EXISTS idx_atendimentos_data ON atendimentos(data);
