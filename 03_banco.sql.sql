-- 03_banco.sql
-- Banco relacional SQLite para controle de calibração - Schulz S.A.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS tecnico_solicitante (
    id_pessoa INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL CHECK (length(trim(nome)) > 0),
    tipo_papel TEXT NOT NULL
        CHECK (tipo_papel IN ('TECNICO', 'SIGNATARIO', 'SOLICITANTE')),
    setor TEXT,
    UNIQUE (nome, tipo_papel, setor)
);

CREATE TABLE IF NOT EXISTS equipamento (
    id_equipamento INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_instrumento TEXT NOT NULL UNIQUE
        CHECK (length(trim(codigo_instrumento)) > 0),
    denominacao TEXT NOT NULL,
    fabricante TEXT DEFAULT 'NÃO CONSTA',
    padrao_utilizado TEXT NOT NULL,
    certificado_padrao TEXT NOT NULL,
    validade_padrao TEXT NOT NULL
        CHECK (date(validade_padrao) IS NOT NULL),
    procedimento TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS medicao (
    id_medicao INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_certificado TEXT NOT NULL,
    id_equipamento INTEGER NOT NULL,
    data_calibracao TEXT NOT NULL
        CHECK (date(data_calibracao) IS NOT NULL),
    parametro TEXT NOT NULL,
    valor_nominal REAL NOT NULL,
    tolerancia_pos REAL NOT NULL,
    tolerancia_neg REAL NOT NULL,
    valor_obtido REAL NOT NULL,
    erro_calculado REAL NOT NULL,
    status_parametro TEXT NOT NULL
        CHECK (status_parametro IN ('APROVADO', 'REPROVADO')),
    incerteza_medicao REAL NOT NULL,
    id_tecnico INTEGER NOT NULL,
    id_signatario INTEGER NOT NULL,
    FOREIGN KEY (id_equipamento) REFERENCES equipamento(id_equipamento),
    FOREIGN KEY (id_tecnico) REFERENCES tecnico_solicitante(id_pessoa),
    FOREIGN KEY (id_signatario) REFERENCES tecnico_solicitante(id_pessoa),
    UNIQUE (id_equipamento, data_calibracao, parametro)
);

-- Índices para consultas frequentes no histórico.
CREATE INDEX IF NOT EXISTS idx_medicao_equipamento
    ON medicao (id_equipamento, data_calibracao);
CREATE INDEX IF NOT EXISTS idx_medicao_certificado
    ON medicao (numero_certificado);
CREATE INDEX IF NOT EXISTS idx_medicao_status
    ON medicao (status_parametro);

-- Regra RN-02: não permitir medição com padrão vencido na data do ensaio.
CREATE TRIGGER IF NOT EXISTS trg_validar_validade_padrao
BEFORE INSERT ON medicao
FOR EACH ROW
WHEN date(NEW.data_calibracao) >
     (SELECT date(validade_padrao)
        FROM equipamento
       WHERE id_equipamento = NEW.id_equipamento)
BEGIN
    SELECT RAISE(ABORT, 'Emissão bloqueada: padrão metrológico vencido.');
END;

CREATE TRIGGER IF NOT EXISTS trg_validar_erro_medicao
BEFORE INSERT ON medicao
FOR EACH ROW
WHEN abs(NEW.erro_calculado - (NEW.valor_obtido - NEW.valor_nominal)) > 0.0000001
BEGIN
    SELECT RAISE(ABORT, 'Erro calculado divergente de valor obtido - valor nominal.');
END;

CREATE TRIGGER IF NOT EXISTS trg_validar_status_medicao
BEFORE INSERT ON medicao
FOR EACH ROW
WHEN NEW.status_parametro !=
     CASE
       WHEN (NEW.valor_obtido - NEW.valor_nominal)
            BETWEEN NEW.tolerancia_neg AND NEW.tolerancia_pos
       THEN 'APROVADO'
       ELSE 'REPROVADO'
     END
BEGIN
    SELECT RAISE(ABORT, 'Status incompatível com a faixa de tolerância.');
END;
