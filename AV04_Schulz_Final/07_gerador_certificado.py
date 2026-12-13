import csv
import re
import sqlite3
import sys
import traceback
from pathlib import Path
from datetime import datetime
import importlib.util
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

BASE = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("classes_schulz", BASE / "04_classes.py")
modulo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo)
ConexaoBanco, Tecnico, Equipamento, Medicao = modulo.ConexaoBanco, modulo.Tecnico, modulo.Equipamento, modulo.Medicao
BANCO = ConexaoBanco(str(BASE / "schulz_calibracao.db"))

def normalizar_cabecalho(valor):
    valor = str(valor or "").strip().upper()
    valor = re.sub(r"[^A-Z0-9]+", "_", valor)
    return valor.strip("_")

ALIASES = {
    "MATRICULA": ("MATRICULA", "REGISTRO", "ID_TECNICO"),
    "TECNICO": ("TECNICO", "NOME_TECNICO", "RESPONSAVEL"),
    "SETOR": ("SETOR",),
    "CODIGO_TAG": ("CODIGO_TAG", "TAG", "CODIGO", "CODIGO_INSTRUMENTO"),
    "DESCRICAO": ("DESCRICAO", "EQUIPAMENTO", "INSTRUMENTO"),
    "FABRICANTE": ("FABRICANTE", "MARCA"),
    "DATA_CALIBRACAO": ("DATA_CALIBRACAO", "DATA", "DATA_CALIBRACAO"),
    "PARAMETRO": ("PARAMETRO", "ELEMENTO"),
    "VALOR_NOMINAL": ("VALOR_NOMINAL", "NOMINAL"),
    "TOLERANCIA_MINIMA": ("TOLERANCIA_MINIMA", "TOL_MIN", "LIMITE_MINIMO"),
    "TOLERANCIA_MAXIMA": ("TOLERANCIA_MAXIMA", "TOL_MAX", "LIMITE_MAXIMO"),
    "VALOR_OBTIDO": ("VALOR_OBTIDO", "VALOR_MEDIDO", "MEDIDO"),
    "INCERTEZA": ("INCERTEZA",)
}

def obter(linha, campo, padrao=None):
    for chave in ALIASES[campo]:
        if linha.get(chave) not in (None, ""):
            return linha[chave]
    return padrao

def numero(valor):
    if valor is None or str(valor).strip() == "":
        raise ValueError("campo numérico vazio")
    return float(str(valor).strip().replace(",", "."))

def data_iso(valor):
    s = str(valor or "").strip()
    for formato in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(s, formato).strftime("%Y-%m-%d")
        except ValueError:
            pass
    raise ValueError("data inválida; use DD/MM/AAAA ou AAAA-MM-DD")

def ler_planilha(caminho):
    caminho = Path(caminho)
    if caminho.suffix.lower() in (".xlsx", ".xlsm"):
        try:
            import openpyxl
        except ImportError:
            raise RuntimeError("Para importar Excel, instale openpyxl pelo requirements.txt.")
        wb = openpyxl.load_workbook(caminho, data_only=True, read_only=True)
        ws = wb.active
        valores = list(ws.iter_rows(values_only=True))
        if not valores:
            return []
        cabecalhos = [normalizar_cabecalho(v) for v in valores[0]]
        return [dict(zip(cabecalhos, linha)) for linha in valores[1:] if any(v is not None for v in linha)]
    with open(caminho, "r", encoding="utf-8-sig", newline="") as arquivo:
        amostra = arquivo.read(2048)
        arquivo.seek(0)
        try:
            dialeto = csv.Sniffer().sniff(amostra, delimiters=";,|\\t")
        except csv.Error:
            dialeto = csv.excel
        leitor = csv.DictReader(arquivo, dialect=dialeto)
        return [{normalizar_cabecalho(k): v for k, v in linha.items()} for linha in leitor]

def localizar_ou_criar_tecnico(matricula, nome, setor):
    achou = BANCO.consultar("SELECT id_tecnico FROM tecnicos WHERE matricula=?", (matricula,))
    if achou:
        return achou[0]["id_tecnico"]
    return Tecnico(matricula, nome, setor).salvar(BANCO)

def localizar_ou_criar_equipamento(tag, descricao, fabricante):
    achou = BANCO.consultar("SELECT id_equipamento FROM equipamentos WHERE codigo_tag=?", (tag,))
    if achou:
        return achou[0]["id_equipamento"]
    return Equipamento(tag, descricao, fabricante).salvar(BANCO)

def importar_planilha(caminho):
    linhas = ler_planilha(caminho)
    importados, rejeitados, mensagens = 0, 0, []
    for indice, linha in enumerate(linhas, start=2):
        try:
            # Higienização: normaliza cabeçalhos, espaços, campos vazios e decimais.
            matricula = str(obter(linha, "MATRICULA", "T001")).strip() or "T001"
            nome = str(obter(linha, "TECNICO", "José Alcides Rosa Junior")).strip() or "José Alcides Rosa Junior"
            setor = str(obter(linha, "SETOR", "Metrologia")).strip() or "Metrologia"
            tag = str(obter(linha, "CODIGO_TAG", "")).strip()
            descricao = str(obter(linha, "DESCRICAO", "Dispositivo de controle")).strip() or "Dispositivo de controle"
            fabricante = str(obter(linha, "FABRICANTE", "NÃO CONSTA")).strip() or "NÃO CONSTA"
            if not tag:
                raise ValueError("código TAG não informado")
            data = data_iso(obter(linha, "DATA_CALIBRACAO"))
            parametro = str(obter(linha, "PARAMETRO", "")).strip()
            if not parametro:
                raise ValueError("parâmetro não informado")
            nominal = numero(obter(linha, "VALOR_NOMINAL"))
            tol_min = numero(obter(linha, "TOLERANCIA_MINIMA"))
            tol_max = numero(obter(linha, "TOLERANCIA_MAXIMA"))
            obtido = numero(obter(linha, "VALOR_OBTIDO"))
            incerteza = numero(obter(linha, "INCERTEZA", "0.002"))
            if tol_min > tol_max:
                raise ValueError("tolerância mínima maior que a máxima")
            id_t = localizar_ou_criar_tecnico(matricula, nome, setor)
            id_e = localizar_ou_criar_equipamento(tag, descricao, fabricante)
            duplicado = BANCO.consultar(
                "SELECT id_medicao FROM medicoes WHERE id_equipamento=? AND id_tecnico=? AND data_calibracao=? AND parametro=?",
                (id_e, id_t, data, parametro))
            if duplicado:
                mensagens.append(f"Linha {indice}: medição duplicada ignorada.")
                continue
            Medicao(id_e, id_t, data, parametro, nominal, tol_min, tol_max, obtido, incerteza).salvar(BANCO)
            importados += 1
        except Exception as erro:
            rejeitados += 1
            mensagens.append(f"Linha {indice}: {erro}")
            with open(BASE / "logs" / "erros_importacao.txt", "a", encoding="utf-8") as log:
                log.write(f"{Path(caminho).name} | linha {indice} | {erro}\\n")
    return importados, rejeitados, mensagens

SQL_RELATORIO = """
SELECT m.id_medicao, e.codigo_tag, e.descricao, e.fabricante,
       t.matricula, t.nome AS tecnico, t.setor,
       m.data_calibracao, m.parametro, m.valor_nominal,
       m.tolerancia_minima, m.tolerancia_maxima, m.valor_obtido,
       m.erro, m.incerteza, m.status
FROM medicoes m
INNER JOIN equipamentos e ON m.id_equipamento=e.id_equipamento
INNER JOIN tecnicos t ON m.id_tecnico=t.id_tecnico
ORDER BY m.data_calibracao DESC, e.codigo_tag, m.parametro
"""

def consultar_medicoes():
    return BANCO.consultar(SQL_RELATORIO)

def gerar_certificado(codigo_tag, data_calibracao):
    registros = BANCO.consultar(SQL_RELATORIO + " ")
    registros = [r for r in registros if r["codigo_tag"] == codigo_tag and r["data_calibracao"] == data_calibracao]
    if not registros:
        raise ValueError("Não existem medições para o equipamento e data selecionados.")
    status_global = "APROVADO" if all(r["status"] == "APROVADO" for r in registros) else "REPROVADO"
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.lib import colors
    except ImportError:
        raise RuntimeError("Biblioteca reportlab ausente. Execute: pip install -r requirements.txt")
    pasta = BASE / "certificados"
    pasta.mkdir(exist_ok=True)
    nome = f"certificado_{re.sub(r'[^A-Za-z0-9_-]', '_', codigo_tag)}_{data_calibracao}.pdf"
    destino = pasta / nome
    estilos = getSampleStyleSheet()
    elementos = [
        Paragraph("CERTIFICADO DE CALIBRAÇÃO — SCHULZ S.A.", estilos["Title"]),
        Paragraph("Relatório gerado pelo MVP acadêmico AV04", estilos["Normal"]),
        Spacer(1, 10),
        Paragraph(f"<b>Equipamento:</b> {codigo_tag} — {registros[0]['descricao']}", estilos["Normal"]),
        Paragraph(f"<b>Fabricante:</b> {registros[0]['fabricante']} | <b>Técnico:</b> {registros[0]['tecnico']} ({registros[0]['setor']})", estilos["Normal"]),
        Paragraph(f"<b>Data da calibração:</b> {data_calibracao}", estilos["Normal"]),
        Spacer(1, 10)
    ]
    dados = [["Parâmetro", "Nominal", "Tol. mín.", "Tol. máx.", "Obtido", "Erro", "Status"]]
    for r in registros:
        dados.append([r["parametro"], f'{r["valor_nominal"]:.4f}', f'{r["tolerancia_minima"]:.4f}',
                      f'{r["tolerancia_maxima"]:.4f}', f'{r["valor_obtido"]:.4f}', f'{r["erro"]:.4f}', r["status"]])
    tabela = Table(dados, repeatRows=1)
    tabela.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17365D")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("GRID", (0,0), (-1,-1), .4, colors.grey),
        ("FONTSIZE", (0,0), (-1,-1), 7),
        ("VALIGN", (0,0), (-1,-1), "MIDDLE")
    ]))
    elementos += [tabela, Spacer(1, 12),
        Paragraph(f"<b>RESULTADO FINAL: {status_global}</b>", estilos["Heading2"]),
        Paragraph(f"Incerteza informada: {registros[0]['incerteza']:.4f}", estilos["Normal"]),
        Spacer(1, 12),
        Paragraph("Documento demonstrativo para fins académicos. A emissão oficial depende da validação do modelo e das regras metrológicas pela Schulz S.A.", estilos["Italic"])]
    SimpleDocTemplate(str(destino), pagesize=A4).build(elementos)
    return destino, status_global

class Aplicacao(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Schulz S.A. — Sistema de Calibração AV04")
        self.geometry("1100x650")
        ttk.Label(self, text="SISTEMA DE CONTROLE DE CALIBRAÇÃO — SCHULZ S.A.", font=("Arial", 15, "bold")).pack(pady=12)
        botoes = ttk.Frame(self); botoes.pack(pady=5)
        ttk.Button(botoes, text="Importar planilha", command=self.importar).grid(row=0, column=0, padx=5)
        ttk.Button(botoes, text="Atualizar consulta", command=self.atualizar).grid(row=0, column=1, padx=5)
        ttk.Button(botoes, text="Gerar certificado", command=self.certificado).grid(row=0, column=2, padx=5)
        self.status = ttk.Label(self, text="Banco SQLite conectado.")
        self.status.pack(pady=5)
        colunas = ("tag","data","parametro","tecnico","nominal","obtido","erro","status")
        self.grade = ttk.Treeview(self, columns=colunas, show="headings", height=22)
        rotulos = ("TAG","Data","Parâmetro","Técnico","Nominal","Obtido","Erro","Status")
        larguras = (100,100,170,190,90,90,80,100)
        for c,l,w in zip(colunas,rotulos,larguras):
            self.grade.heading(c,text=l); self.grade.column(c,width=w)
        self.grade.pack(fill="both", expand=True, padx=12, pady=10)
        self.atualizar()

    def atualizar(self):
        for item in self.grade.get_children(): self.grade.delete(item)
        try:
            for r in consultar_medicoes():
                self.grade.insert("", "end", values=(r["codigo_tag"],r["data_calibracao"],r["parametro"],r["tecnico"],
                    f'{r["valor_nominal"]:.4f}',f'{r["valor_obtido"]:.4f}',f'{r["erro"]:.4f}',r["status"]))
            self.status.config(text=f"{len(self.grade.get_children())} medição(ões) encontradas no SQLite.")
        except Exception as e:
            messagebox.showerror("Erro na consulta", str(e))

    def importar(self):
        caminho = filedialog.askopenfilename(filetypes=[("Planilhas","*.csv *.txt *.xlsx *.xlsm"),("Todos","*.*")])
        if not caminho: return
        try:
            qtd, rejeitadas, mensagens = importar_planilha(caminho)
            self.atualizar()
            texto = f"Importadas: {qtd} | Rejeitadas: {rejeitadas}"
            self.status.config(text=texto)
            if mensagens:
                messagebox.showwarning("Resultado da importação", texto + "\\n\\n" + "\\n".join(mensagens[:20]))
            else:
                messagebox.showinfo("Importação concluída", texto)
        except Exception as e:
            messagebox.showerror("Falha na importação", str(e))

    def certificado(self):
        dados = consultar_medicoes()
        opcoes = sorted({(r["codigo_tag"],r["data_calibracao"]) for r in dados})
        if not opcoes:
            messagebox.showwarning("Sem dados", "Importe uma planilha antes de gerar certificado."); return
        janela = tk.Toplevel(self); janela.title("Gerar certificado"); janela.geometry("420x160")
        ttk.Label(janela,text="Equipamento / data:").pack(pady=10)
        combo = ttk.Combobox(janela,state="readonly",width=42,values=[f"{tag} | {data}" for tag,data in opcoes])
        combo.pack(pady=5); combo.current(0)
        def emitir():
            tag,data = combo.get().split(" | ",1)
            try:
                caminho,status = gerar_certificado(tag,data)
                messagebox.showinfo("Certificado gerado",f"Resultado: {status}\\nArquivo: {caminho}")
                janela.destroy()
            except Exception as e:
                messagebox.showerror("Erro ao gerar certificado",str(e))
        ttk.Button(janela,text="Emitir PDF",command=emitir).pack(pady=10)

if __name__ == "__main__":
    try:
        Aplicacao().mainloop()
    except Exception as erro:
        with open(BASE / "logs" / "erro_aplicacao.txt","a",encoding="utf-8") as log:
            log.write(traceback.format_exc()+"\\n")
        messagebox.showerror("Erro",str(erro))
