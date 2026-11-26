import logging
import subprocess
import sys
import time
from pathlib import Path
import config

log = logging.getLogger(__name__)


def executar_script(nome):
    subprocess.run([sys.executable, str(config.RAIZ / "src" / nome)], cwd=config.RAIZ, check=True)


def etapa_ingestao():
    executar_script("ingerir_musica.py")
    executar_script("ingerir_mxmh.py")


def etapa_transformacao():
    executar_script("transformar_musica.py")
    executar_script("transformar_mxmh.py")


def etapa_enriquecimento():
    executar_script("enriquecer.py")


def etapa_carga():
    executar_script("carga.py")


def etapa_modelagem():
    subprocess.run(["dbt", "run"], cwd=config.RAIZ / "ecox14", check=True)
    subprocess.run(["dbt", "test"], cwd=config.RAIZ / "ecox14", check=True)
    import carga
    con = carga.conectar()
    try:
        carga.conferir(con)
    finally:
        con.close()


ETAPAS = [
    ("ingestao", etapa_ingestao),
    ("transformacao", etapa_transformacao),
    ("enriquecimento", etapa_enriquecimento),
    ("carga", etapa_carga),
    ("modelagem", etapa_modelagem),
]


def main(etapa_inicial=None):
    config.configurar_log()
    nomes = [nome for nome, _ in ETAPAS]
    if etapa_inicial and etapa_inicial not in nomes:
        raise ValueError(f"Etapa inválida: {etapa_inicial}. Opções: {', '.join(nomes)}")
    iniciar = etapa_inicial is None
    for nome, funcao in ETAPAS:
        if nome == etapa_inicial:
            iniciar = True
        if not iniciar:
            continue
        inicio = time.time()
        log.info("etapa %s: inicio", nome)
        try:
            funcao()
        except Exception:
            log.exception("etapa %s falhou", nome)
            raise
        log.info("etapa %s: fim em %.1fs", nome, time.time() - inicio)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
