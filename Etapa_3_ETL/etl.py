import os
from datetime import datetime

import mysql.connector
import pandas as pd

from config import DB_CONFIG, OLTP_DATABASE, DW_DATABASE, LOG_FOLDER


def get_connection(database: str):
    return mysql.connector.connect(
        **DB_CONFIG,
        database=database,
        autocommit=False
    )


def log(message: str):
    os.makedirs(LOG_FOLDER, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line)

    with open(os.path.join(LOG_FOLDER, "etl_log.txt"), "a", encoding="utf-8") as file:
        file.write(line + "\n")


def extract():
    log("EXTRACT: iniciando extração do OLTP.")

    connection = get_connection(OLTP_DATABASE)
    query = """
        SELECT
            id_resposta,
            id_estudante,
            codigo_anonimo,
            curso,
            id_questao,
            numero_questao,
            assunto,
            eixo_tematico,
            alternativa_marcada,
            alternativa_correta_preliminar,
            origem_gabarito,
            acertou,
            tempo_resposta_segundos,
            data_hora_resposta,
            origem_dado
        FROM vw_resultado_respostas
    """

    df = pd.read_sql(query, connection)
    connection.close()

    log(f"EXTRACT: {len(df)} registros extraídos da visão vw_resultado_respostas.")
    return df


def validate(df: pd.DataFrame):
    log("VALIDATION: iniciando validações.")

    expected_records = 450
    if len(df) != expected_records:
        raise ValueError(
            f"Quantidade inesperada de respostas: {len(df)}. Esperado: {expected_records}."
        )

    if df.isnull().any().any():
        null_columns = df.columns[df.isnull().any()].tolist()
        raise ValueError(f"Valores nulos encontrados nas colunas: {null_columns}.")

    duplicated = df.duplicated(subset=["id_estudante", "id_questao"]).sum()
    if duplicated > 0:
        raise ValueError(f"{duplicated} respostas duplicadas encontradas.")

    invalid_results = ~df["acertou"].isin([0, 1])
    if invalid_results.any():
        raise ValueError("Existem registros com valor inválido na coluna acertou.")

    students = df["id_estudante"].nunique()
    questions = df["id_questao"].nunique()

    if students != 30:
        raise ValueError(f"Quantidade inesperada de estudantes: {students}.")
    if questions != 15:
        raise ValueError(f"Quantidade inesperada de questões: {questions}.")

    log("VALIDATION: dados íntegros, sem duplicidades e com 450 respostas.")


def transform(df: pd.DataFrame):
    log("TRANSFORM: preparando dimensões e tabela fato.")

    # Garante tipo datetime
    df["data_hora_resposta"] = pd.to_datetime(df["data_hora_resposta"])

    # 1. DIM_ESTUDANTE
    dim_estudante = (
        df[["id_estudante", "codigo_anonimo", "curso", "origem_dado"]]
        .drop_duplicates(subset=["id_estudante"])
        .sort_values("id_estudante")
        .reset_index(drop=True)
    )
    dim_estudante.insert(0, "sk_estudante", range(1, len(dim_estudante) + 1))

    # 2. DIM_QUESTAO
    dim_questao = (
        df[[
            "id_questao",
            "numero_questao",
            "alternativa_correta_preliminar",
            "origem_gabarito"
        ]]
        .drop_duplicates(subset=["id_questao"])
        .rename(columns={"alternativa_correta_preliminar": "gabarito_preliminar"})
        .sort_values("numero_questao")
        .reset_index(drop=True)
    )
    dim_questao.insert(0, "sk_questao", range(1, len(dim_questao) + 1))

    # 3. DIM_ASSUNTO
    dim_assunto = (
        df[["assunto", "eixo_tematico"]]
        .drop_duplicates()
        .sort_values(["eixo_tematico", "assunto"])
        .reset_index(drop=True)
    )
    dim_assunto.insert(0, "sk_assunto", range(1, len(dim_assunto) + 1))

    # 4. DIM_TEMPO
    meses_pt = {
        1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
        5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
        9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"
    }
    dias_semana_pt = {
        1: "Segunda-feira", 2: "Terça-feira", 3: "Quarta-feira",
        4: "Quinta-feira", 5: "Sexta-feira", 6: "Sábado", 7: "Domingo"
    }

    datas_unicas = pd.Series(df["data_hora_resposta"].dt.date.unique()).sort_values().reset_index(drop=True)
    dim_tempo_rows = []
    for dt in datas_unicas:
        ts = pd.Timestamp(dt)
        sk_tempo = int(ts.strftime("%Y%m%d"))
        mes = ts.month
        semestre = 1 if mes <= 6 else 2
        trimestre = (mes - 1) // 3 + 1
        dia_semana = ts.isoweekday()  # 1 = segunda ... 7 = domingo
        dim_tempo_rows.append({
            "sk_tempo": sk_tempo,
            "data_completa": dt,
            "ano": ts.year,
            "semestre": semestre,
            "trimestre": trimestre,
            "mes": mes,
            "nome_mes": meses_pt[mes],
            "dia": ts.day,
            "dia_semana": dia_semana,
            "nome_dia_semana": dias_semana_pt[dia_semana]
        })
    dim_tempo = pd.DataFrame(dim_tempo_rows)

    # 5. FATO_RESPOSTA (Lookup das surrogate keys)
    df_fato = df.copy()
    df_fato["data_completa"] = df_fato["data_hora_resposta"].dt.date

    df_fato = df_fato.merge(dim_estudante[["sk_estudante", "id_estudante"]], on="id_estudante", how="left")
    df_fato = df_fato.merge(dim_questao[["sk_questao", "id_questao"]], on="id_questao", how="left")
    df_fato = df_fato.merge(dim_assunto[["sk_assunto", "assunto", "eixo_tematico"]], on=["assunto", "eixo_tematico"], how="left")
    df_fato = df_fato.merge(dim_tempo[["sk_tempo", "data_completa"]], on="data_completa", how="left")

    df_fato = df_fato.sort_values("id_resposta").reset_index(drop=True)
    df_fato.insert(0, "sk_resposta", range(1, len(df_fato) + 1))

    fato_resposta = df_fato[[
        "sk_resposta",
        "id_resposta",
        "sk_estudante",
        "sk_questao",
        "sk_assunto",
        "sk_tempo",
        "alternativa_marcada",
        "acertou",
        "tempo_resposta_segundos",
        "data_hora_resposta",
        "origem_dado"
    ]].rename(columns={"id_resposta": "id_resposta_oltp"})

    # Converte Timestamp do pandas para datetime nativo do Python para evitar erro no mysql-connector
    # fato_resposta["data_hora_resposta"] = fato_resposta["data_hora_resposta"].dt.to_pydatetime()
    fato_resposta["data_hora_resposta"] = [
    dt.to_pydatetime() for dt in fato_resposta["data_hora_resposta"]
]

    log(
        "TRANSFORM: dimensões e fato preparados. "
        f"Estudantes: {len(dim_estudante)}; "
        f"Questões: {len(dim_questao)}; "
        f"Assuntos: {len(dim_assunto)}; "
        f"Datas: {len(dim_tempo)}; "
        f"Registros de fato: {len(fato_resposta)}."
    )

    return dim_estudante, dim_questao, dim_tempo, dim_assunto, fato_resposta


def load(
    dim_estudante,
    dim_questao,
    dim_tempo,
    dim_assunto,
    fato_resposta
):
    log("LOAD: iniciando carga no Data Warehouse.")

    connection = get_connection(DW_DATABASE)
    cursor = connection.cursor()

    cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")

    cursor.execute("TRUNCATE TABLE fato_resposta;")
    cursor.execute("TRUNCATE TABLE dim_estudante;")
    cursor.execute("TRUNCATE TABLE dim_questao;")
    cursor.execute("TRUNCATE TABLE dim_tempo;")
    cursor.execute("TRUNCATE TABLE dim_assunto;")

    # insert_estudante = """
    #     INSERT INTO dim_estudante
    #     (sk_estudante, id_estudante, codigo_anonimo, curso, origem_dado)
    #     VALUES (%s, %s, %s, %s, %s)
    # """
    # cursor.executemany(
    #     insert_estudante,
    #     dim_estudante.itertuples(index=False, name=None)
    # )

    # insert_questao = """
    #     INSERT INTO dim_questao
    #     (sk_questao, id_questao, numero_questao, gabarito_preliminar, origem_gabarito)
    #     VALUES (%s, %s, %s, %s, %s)
    # """
    # cursor.executemany(
    #     insert_questao,
    #     dim_questao.itertuples(index=False, name=None)
    # )

    # insert_assunto = """
    #     INSERT INTO dim_assunto
    #     (sk_assunto, assunto, eixo_tematico)
    #     VALUES (%s, %s, %s)
    # """
    # cursor.executemany(
    #     insert_assunto,
    #     dim_assunto.itertuples(index=False, name=None)
    # )

    # insert_tempo = """
    #     INSERT INTO dim_tempo
    #     (sk_tempo, data_completa, ano, semestre, trimestre, mes, nome_mes, dia, dia_semana, nome_dia_semana)
    #     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    # """
    # cursor.executemany(
    #     insert_tempo,
    #     dim_tempo.itertuples(index=False, name=None)
    # )

    # insert_fato = """
    #     INSERT INTO fato_resposta
    #     (sk_resposta, id_resposta_oltp, sk_estudante, sk_questao, sk_assunto, sk_tempo,
    #      alternativa_marcada, acertou, tempo_resposta_segundos, data_hora_resposta, origem_dado)
    #     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    # """
    # cursor.executemany(
    #     insert_fato,
    #     fato_resposta.itertuples(index=False, name=None)
    # )

    insert_estudante = """
        INSERT INTO dim_estudante
        (sk_estudante, id_estudante, codigo_anonimo, curso, origem_dado)
        VALUES (%s, %s, %s, %s, %s)
    """
    cursor.executemany(-
        insert_estudante,
        list(dim_estudante.itertuples(index=False, name=None))
    )

    insert_questao = """
        INSERT INTO dim_questao
        (sk_questao, id_questao, numero_questao, gabarito_preliminar, origem_gabarito)
        VALUES (%s, %s, %s, %s, %s)
    """
    cursor.executemany(
        insert_questao,
        list(dim_questao.itertuples(index=False, name=None))
    )

    insert_assunto = """
        INSERT INTO dim_assunto
        (sk_assunto, assunto, eixo_tematico)
        VALUES (%s, %s, %s)
    """
    cursor.executemany(
        insert_assunto,
        list(dim_assunto.itertuples(index=False, name=None))
    )

    insert_tempo = """
        INSERT INTO dim_tempo
        (sk_tempo, data_completa, ano, semestre, trimestre, mes, nome_mes, dia, dia_semana, nome_dia_semana)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    cursor.executemany(
        insert_tempo,
        list(dim_tempo.itertuples(index=False, name=None))
    )

    insert_fato = """
        INSERT INTO fato_resposta
        (sk_resposta, id_resposta_oltp, sk_estudante, sk_questao, sk_assunto, sk_tempo,
         alternativa_marcada, acertou, tempo_resposta_segundos, data_hora_resposta, origem_dado)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    cursor.executemany(
        insert_fato,
        list(fato_resposta.itertuples(index=False, name=None))
    )

    cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")
    connection.commit()
    cursor.close()
    connection.close()

    log(
        f"LOAD: carga concluída. "
        f"{len(fato_resposta)} registros inseridos em fato_resposta."
    )


def validate_dw():
    log("DW VALIDATION: conferindo carga do Data Warehouse.")

    connection = get_connection(DW_DATABASE)
    cursor = connection.cursor()

    validations = {
        "dim_estudante": 30,
        "dim_questao": 15,
        "dim_assunto": 15,
        "dim_tempo": 1,
        "fato_resposta": 450,
    }

    for table, expected in validations.items():
        cursor.execute(f"SELECT COUNT(*) FROM {table};")
        total = cursor.fetchone()[0]

        if total != expected:
            raise ValueError(
                f"Validação falhou em {table}: {total} registros; esperado {expected}."
            )

        log(f"DW VALIDATION: {table} contém {total} registros.")

    cursor.execute("""
        SELECT
            COUNT(*) AS total_respostas,
            SUM(acertou) AS total_acertos,
            ROUND(100 * SUM(acertou) / COUNT(*), 2) AS taxa_acerto
        FROM fato_resposta;
    """)

    total, acertos, taxa = cursor.fetchone()
    cursor.close()
    connection.close()

    log(
        f"DW VALIDATION: {total} respostas; "
        f"{acertos} acertos; taxa de acerto de {taxa}%."
    )


def main():
    start = datetime.now()
    log("ETL ENADE ANALYTICS: execução iniciada.")

    try:
        df = extract()
        validate(df)

        dim_estudante, dim_questao, dim_tempo, dim_assunto, fato_resposta = transform(df)

        load(
            dim_estudante,
            dim_questao,
            dim_tempo,
            dim_assunto,
            fato_resposta
        )

        validate_dw()

        duration = (datetime.now() - start).total_seconds()
        log(f"ETL ENADE ANALYTICS: execução concluída em {duration:.2f} segundos.")

    except Exception as error:
        log(f"ERRO: {error}")
        raise


if __name__ == "__main__":
    main()