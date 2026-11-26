import logging
import duckdb
from config import PRATA, OURO, BANCO

log = logging.getLogger(__name__)


def conectar():
    OURO.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(BANCO))


def criar_esquemas(con):
    con.execute("CREATE SCHEMA IF NOT EXISTS prata")
    con.execute("CREATE SCHEMA IF NOT EXISTS ouro")


def carregar_prata(con):
    arquivos = {
        "musica": PRATA / "musica_enriquecido.parquet",
        "mxmh": PRATA / "mxmh_enriquecido.parquet",
    }
    for tabela, caminho in arquivos.items():
        if not caminho.exists():
            raise FileNotFoundError(f"Parquet não encontrado: {caminho}")
        parquet = caminho.as_posix().replace("'", "''")
        con.execute(f"CREATE OR REPLACE TABLE prata.{tabela} AS SELECT * FROM read_parquet('{parquet}')")
        total = con.execute(f"SELECT COUNT(*) FROM prata.{tabela}").fetchone()[0]
        log.info("prata.%s carregada: %s registros", tabela, total)


def construir_ouro(con):
    # Implementação SQL inicial mantida para comparação didática com a migração para dbt.
    # A construção oficial da Ouro é feita pelos modelos em ecox14/.
    con.execute("""CREATE OR REPLACE TABLE ouro.dim_faixa_etaria AS
        SELECT * FROM (VALUES ('10-17'), ('18-25'), ('26-40'), ('41+')) AS t(faixa_etaria)""")
    con.execute("""CREATE OR REPLACE TABLE ouro.fato_pratica_musical AS
        SELECT faixa_etaria_comparacao AS faixa_etaria, COUNT(*) AS total_registros,
               AVG(Heart_Rate) AS media_batimentos, AVG(Blood_Pressure) AS media_pressao,
               AVG(Stress_Level) AS media_estresse, AVG(Focus_Time) AS media_foco
        FROM prata.musica WHERE faixa_etaria_comparacao IS NOT NULL
        GROUP BY 1""")
    con.execute("""CREATE OR REPLACE TABLE ouro.fato_habito_musical AS
        SELECT faixa_etaria_comparacao AS faixa_etaria, COUNT(*) AS total_registros,
               AVG("Hours per day") AS media_horas_musica,
               AVG(Anxiety) AS media_ansiedade, AVG(Depression) AS media_depressao,
               AVG(Insomnia) AS media_insonia, AVG(OCD) AS media_toc,
               AVG(indice_sofrimento_mental) AS media_indice_sofrimento
        FROM prata.mxmh WHERE faixa_etaria_comparacao IS NOT NULL
        GROUP BY 1""")
    con.execute("""CREATE OR REPLACE VIEW ouro.vw_influencia_musica AS
        SELECT d.faixa_etaria, p.total_registros AS registros_pratica,
               p.media_batimentos, p.media_pressao, p.media_estresse, p.media_foco,
               h.total_registros AS registros_habitos, h.media_horas_musica,
               h.media_ansiedade, h.media_depressao, h.media_insonia, h.media_toc,
               h.media_indice_sofrimento
        FROM ouro.dim_faixa_etaria d
        LEFT JOIN ouro.fato_pratica_musical p USING (faixa_etaria)
        LEFT JOIN ouro.fato_habito_musical h USING (faixa_etaria)""")


def um_valor(con, sql):
    return con.execute(sql).fetchone()[0]


def conferir(con):
    for tabela in ("fato_pratica_musical", "fato_habito_musical"):
        total = um_valor(con, f"SELECT COUNT(*) FROM ouro.{tabela}")
        log.info("ouro.%s: %s grupos", tabela, total)


def main():
    con = conectar()
    try:
        criar_esquemas(con)
        carregar_prata(con)
        # construir_ouro(con)  # aposentada na aula 10: agora o dbt constrói a Ouro.
    finally:
        con.close()


if __name__ == "__main__":
    from config import configurar_log
    configurar_log()
    main()
