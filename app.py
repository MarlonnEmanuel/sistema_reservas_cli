import os
import psycopg
from psycopg.rows import dict_row

DB_CONFIG = {
    "dbname": "sistema_reservas6",
    "user": "postgres",
    "password": "123mega123",
    "host": "localhost",
    "port": "5432"
}

def conectar():
    return psycopg.connect(**DB_CONFIG, row_factory=dict_row)

def menu():
    print("\n=== SISTEMA DE RESERVAS (CLI) ===")
    print("1. Listar agenda do dia (View)")
    print("2. Listar resumo de reservas por usuário (View)")
    print("3. Criar nova reserva (Function + Trigger)")
    print("4. Ver logs de auditoria")
    print("0. Sair")

def listar_agenda_dia():
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM v_agenda_dia;")
            resultados = cur.fetchall()
            print("\n--- AGENDA DO DIA ---")
            if not resultados:
                print("Nenhuma reserva para hoje.")
            for row in resultados:
                print(f"Sala: {row['sala_id_sala']} | Início: {row['inicio']} | Fim: {row['fim']} | Status: {row['status_reserva']}")

def listar_reservas_usuario():
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM v_reservas_usuario;")
            resultados = cur.fetchall()
            print("\n--- RESUMO DE RESERVAS POR USUÁRIO ---")
            for row in resultados:
                print(f"ID: {row['id_usuario']} | Usuário: {row['nome_usuario']} | Total de Reservas: {row['total_reservas']}")

def criar_reserva_cli():
    print("\n--- NOVA RESERVA ---")
    try:
        usuario_id = int(input("ID do Usuário: "))
        sala_id = int(input("ID da Sala: "))
        data_inicio = input("Início (AAAA-MM-DD HH:MM:SS-03): ")
        data_fim = input("Fim (AAAA-MM-DD HH:MM:SS-03): ")

        with conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT criar_reserva(%s, %s, %s, %s);",
                    (usuario_id, sala_id, data_inicio, data_fim)
                )
                conn.commit()
                print("\n[SUCESSO] Reserva realizada com sucesso!")
    except Exception as e:
        print(f"\n[ERRO DO BANCO] {e}")

def ver_logs():
    with conectar() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM log_reserva ORDER BY data_hora_log DESC LIMIT 10;")
            resultados = cur.fetchall()
            print("\n--- ÚLTIMOS LOGS DE AUDITORIA ---")
            for row in resultados:
                print(f"[{row['data_hora_log']}] Op: {row['operacao_log']} | Reserva ID: {row['reserva_id_reserva']} | Usuário Afetado: {row['usuario_afetado']} | Detalhes: {row['detalhes_log']}")

def main():
    while True:
        menu()
        opcao = input("\nEscolha uma opção: ")
        
        if opcao == '1':
            listar_agenda_dia()
        elif opcao == '2':
            listar_reservas_usuario()
        elif opcao == '3':
            criar_reserva_cli()
        elif opcao == '4':
            ver_logs()
        elif opcao == '0':
            print("\nSaindo do sistema...")
            break
        else:
            print("\n[!] Opção inválida. Tente novamente.")

if __name__ == "__main__":
    main()
