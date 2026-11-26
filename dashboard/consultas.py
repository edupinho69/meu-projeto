from pathlib import Path
import duckdb

RAIZ = Path(__file__).resolve().parent.parent
BANCO = RAIZ / "dados" / "ouro" / "projeto.duckdb"


def _consultar(sql, parametros=None):
    con = duckdb.connect(str(BANCO), read_only=True)
    try:
        return con.execute(sql, parametros or []).df()
    finally:
        con.close()


def faixas_etarias():
    return _consultar("select faixa_etaria from ouro.dim_faixa_etaria order by faixa_etaria")


def influencia_por_faixa(faixa_etaria=None):
    sql = "select * from ouro.vw_influencia_musica"
    if faixa_etaria:
        sql += " where faixa_etaria = ?"
        return _consultar(sql + " order by faixa_etaria", [faixa_etaria])
    return _consultar(sql + " order by faixa_etaria")


def pratica_musical():
    return _consultar("select * from ouro.fato_pratica_musical order by faixa_etaria")


def habitos_musicais():
    return _consultar("select * from ouro.fato_habito_musical order by faixa_etaria")
