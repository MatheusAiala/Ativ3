# 04_classes.py - Classes do sistema de calibração da Schulz S.A.
import sqlite3

class ConexaoBanco:
    def __init__(self, nome_banco="schulz_calibracao.db"):
        self.nome_banco = nome_banco
        self.criar_tabelas()

    def conectar(self):
        conexao = sqlite3.connect(self.nome_banco)
        conexao.row_factory = sqlite3.Row
        conexao.execute("PRAGMA foreign_keys = ON")
        return conexao

    def criar_tabelas(self):
        sql = """
        CREATE TABLE IF NOT EXISTS tecnicos (
            id_tecnico INTEGER PRIMARY KEY AUTOINCREMENT,
            matricula TEXT NOT NULL UNIQUE,
            nome TEXT NOT NULL,
            setor TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS equipamentos (
            id_equipamento INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_tag TEXT NOT NULL UNIQUE,
            descricao TEXT NOT NULL,
            fabricante TEXT
        );
        CREATE TABLE IF NOT EXISTS medicoes (
            id_medicao INTEGER PRIMARY KEY AUTOINCREMENT,
            id_equipamento INTEGER NOT NULL,
            id_tecnico INTEGER NOT NULL,
            data_calibracao TEXT NOT NULL,
            parametro TEXT NOT NULL,
            valor_nominal REAL NOT NULL,
            tolerancia_minima REAL NOT NULL,
            tolerancia_maxima REAL NOT NULL,
            valor_obtido REAL NOT NULL,
            erro REAL NOT NULL,
            incerteza REAL NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (id_equipamento) REFERENCES equipamentos(id_equipamento),
            FOREIGN KEY (id_tecnico) REFERENCES tecnicos(id_tecnico)
        );
        """
        try:
            with self.conectar() as db:
                db.executescript(sql)
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro ao criar as tabelas: {erro}")

    def executar(self, sql, valores=()):
        try:
            with self.conectar() as db:
                cursor = db.execute(sql, valores)
                return cursor.lastrowid
        except sqlite3.IntegrityError as erro:
            raise ValueError(f"Erro de integridade nos dados: {erro}")
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro no banco: {erro}")

    def consultar(self, sql, valores=()):
        try:
            with self.conectar() as db:
                return db.execute(sql, valores).fetchall()
        except sqlite3.Error as erro:
            raise RuntimeError(f"Erro na consulta: {erro}")


class Tecnico:
    def __init__(self, matricula, nome, setor, id_tecnico=None):
        self.id_tecnico = id_tecnico
        self.matricula = matricula
        self.nome = nome
        self.setor = setor

    def salvar(self, banco):
        self.id_tecnico = banco.executar(
            "INSERT INTO tecnicos (matricula,nome,setor) VALUES (?,?,?)",
            (self.matricula, self.nome, self.setor))
        return self.id_tecnico

    @staticmethod
    def listar(banco):
        return banco.consultar("SELECT * FROM tecnicos ORDER BY nome")

    def atualizar(self, banco):
        banco.executar("UPDATE tecnicos SET matricula=?,nome=?,setor=? WHERE id_tecnico=?",
                       (self.matricula, self.nome, self.setor, self.id_tecnico))

    def excluir(self, banco):
        banco.executar("DELETE FROM tecnicos WHERE id_tecnico=?", (self.id_tecnico,))


class Equipamento:
    def __init__(self, codigo_tag, descricao, fabricante="", id_equipamento=None):
        self.id_equipamento = id_equipamento
        self.codigo_tag = codigo_tag
        self.descricao = descricao
        self.fabricante = fabricante

    def salvar(self, banco):
        self.id_equipamento = banco.executar(
            "INSERT INTO equipamentos (codigo_tag,descricao,fabricante) VALUES (?,?,?)",
            (self.codigo_tag, self.descricao, self.fabricante))
        return self.id_equipamento

    @staticmethod
    def listar(banco):
        return banco.consultar("SELECT * FROM equipamentos ORDER BY codigo_tag")

    def atualizar(self, banco):
        banco.executar("UPDATE equipamentos SET codigo_tag=?,descricao=?,fabricante=? WHERE id_equipamento=?",
                       (self.codigo_tag, self.descricao, self.fabricante, self.id_equipamento))

    def excluir(self, banco):
        banco.executar("DELETE FROM equipamentos WHERE id_equipamento=?", (self.id_equipamento,))


class Medicao:
    def __init__(self, id_equipamento, id_tecnico, data_calibracao, parametro,
                 valor_nominal, tolerancia_minima, tolerancia_maxima, valor_obtido, incerteza):
        self.id_medicao = None
        self.id_equipamento = id_equipamento
        self.id_tecnico = id_tecnico
        self.data_calibracao = data_calibracao
        self.parametro = parametro
        self.valor_nominal = float(valor_nominal)
        self.tolerancia_minima = float(tolerancia_minima)
        self.tolerancia_maxima = float(tolerancia_maxima)
        self.valor_obtido = float(valor_obtido)
        self.incerteza = float(incerteza)
        self.erro = self.valor_obtido - self.valor_nominal
        self.status = self.validar_status()

    def validar_status(self):
        if self.tolerancia_minima <= self.valor_obtido <= self.tolerancia_maxima:
            return "APROVADO"
        return "REPROVADO"

    def salvar(self, banco):
        self.id_medicao = banco.executar(
            """INSERT INTO medicoes
            (id_equipamento,id_tecnico,data_calibracao,parametro,valor_nominal,
             tolerancia_minima,tolerancia_maxima,valor_obtido,erro,incerteza,status)
             VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (self.id_equipamento,self.id_tecnico,self.data_calibracao,self.parametro,
             self.valor_nominal,self.tolerancia_minima,self.tolerancia_maxima,
             self.valor_obtido,self.erro,self.incerteza,self.status))
        return self.id_medicao

    @staticmethod
    def listar(banco):
        return banco.consultar("SELECT * FROM medicoes ORDER BY data_calibracao DESC")

    def atualizar(self, banco):
        banco.executar("UPDATE medicoes SET valor_obtido=?,erro=?,incerteza=?,status=? WHERE id_medicao=?",
                       (self.valor_obtido,self.erro,self.incerteza,self.status,self.id_medicao))

    def excluir(self, banco):
        banco.executar("DELETE FROM medicoes WHERE id_medicao=?", (self.id_medicao,))
