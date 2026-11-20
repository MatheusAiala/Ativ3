# 05_main.py - Demonstração do MVP
import importlib.util
import sqlite3

spec = importlib.util.spec_from_file_location("classes_schulz", "04_classes.py")
modulo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(modulo)
ConexaoBanco = modulo.ConexaoBanco
Tecnico = modulo.Tecnico
Equipamento = modulo.Equipamento
Medicao = modulo.Medicao

def mostrar_relatorio(banco):
    sql = """
    SELECT m.id_medicao, e.codigo_tag, e.descricao, t.nome AS tecnico, t.setor,
           m.data_calibracao, m.parametro, m.valor_nominal, m.valor_obtido,
           m.erro, m.incerteza, m.status
    FROM medicoes m
    INNER JOIN equipamentos e ON m.id_equipamento = e.id_equipamento
    INNER JOIN tecnicos t ON m.id_tecnico = t.id_tecnico
    ORDER BY m.id_medicao
    """
    print("\n======= RELATÓRIO DE CALIBRAÇÃO =======")
    for item in linhas:
        print(f"\nEquipamento: {item['codigo_tag']} - {item['descricao']}")
        print(f"Técnico: {item['tecnico']} ({item['setor']})")
        print(f"Data: {item['data_calibracao']} | Parâmetro: {item['parametro']}")
        print(f"Nominal: {item['valor_nominal']} | Obtido: {item['valor_obtido']}")
        print(f"Erro: {item['erro']} | Incerteza: {item['incerteza']}")
        print(f"Resultado: {item['status']}")
        print("---------------------------------------")
    if not linhas:
        print("Nenhuma medição cadastrada.")

def main():
    banco = ConexaoBanco()
    tecnico = Tecnico("T001", "José Alcides Rosa Junior", "Metrologia")
    equipamento = Equipamento("703.1208", "Dispositivo de controle", "NÃO CONSTA")

    achou_t = banco.consultar("SELECT id_tecnico FROM tecnicos WHERE matricula=?", (tecnico.matricula,))
    tecnico.id_tecnico = achou_t[0]["id_tecnico"] if achou_t else tecnico.salvar(banco)

    achou_e = banco.consultar("SELECT id_equipamento FROM equipamentos WHERE codigo_tag=?", (equipamento.codigo_tag,))
    equipamento.id_equipamento = achou_e[0]["id_equipamento"] if achou_e else equipamento.salvar(banco)

    ja_tem = banco.consultar("SELECT id_medicao FROM medicoes WHERE id_equipamento=?", (equipamento.id_equipamento,))
    if not ja_tem:
        Medicao(equipamento.id_equipamento, tecnico.id_tecnico, "2026-08-26",
                "62P_POSICAO 1", 10.00, 9.90, 10.10, 10.02, 0.002).salvar(banco)
        Medicao(equipamento.id_equipamento, tecnico.id_tecnico, "2026-08-26",
                "62P_POSICAO 2", 20.00, 19.90, 20.10, 20.15, 0.003).salvar(banco)
    mostrar_relatorio(banco)

if __name__ == "__main__":
    try:
        main()
    except (ValueError, RuntimeError, sqlite3.Error) as erro:
        print(f"Não foi possível concluir a operação: {erro}")
