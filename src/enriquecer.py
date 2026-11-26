import logging
import pandas as pd
from config import PRATA

log = logging.getLogger(__name__)

# As fontes não compartilham pessoas. Portanto, não há junção indivíduo a indivíduo.
# A comparação é feita por uma chave de negócio comum: faixa etária harmonizada.
def faixa_etaria_comparacao(idade):
    if pd.isna(idade):
        return pd.NA
    idade = float(idade)
    if 10 <= idade <= 17:
        return "10-17"
    if 18 <= idade <= 25:
        return "18-25"
    if 26 <= idade <= 40:
        return "26-40"
    if idade >= 41:
        return "41+"
    return pd.NA


def conferir_chaves(musica, mxmh):
    # Conferência dos domínios das chaves antes da comparação agregada.
    chaves_musica = set(musica["faixa_etaria_comparacao"].dropna().unique())
    chaves_mxmh = set(mxmh["faixa_etaria_comparacao"].dropna().unique())
    log.info("faixas só em Música: %s", sorted(chaves_musica - chaves_mxmh))
    log.info("faixas só em MxMH: %s", sorted(chaves_mxmh - chaves_musica))
    log.info("faixas nas duas fontes: %s", sorted(chaves_musica & chaves_mxmh))


def validar(musica, mxmh):
    for nome, df in (("Música", musica), ("MxMH", mxmh)):
        ausentes = int(df["faixa_etaria_comparacao"].isna().sum())
        log.info("%s: %s linhas; %s sem faixa etária comparável", nome, len(df), ausentes)
    return musica, mxmh


def main():
    musica = pd.read_parquet(PRATA / "musica.parquet")
    mxmh = pd.read_parquet(PRATA / "mxmh.parquet")
    musica["faixa_etaria_comparacao"] = musica["Age"].map(faixa_etaria_comparacao)
    mxmh["faixa_etaria_comparacao"] = mxmh["Age"].map(faixa_etaria_comparacao)
    conferir_chaves(musica, mxmh)
    musica, mxmh = validar(musica, mxmh)
    # Mantém as duas populações separadas e prepara uma chave comparável para o dbt.
    musica.to_parquet(PRATA / "musica_enriquecido.parquet", index=False)
    mxmh.to_parquet(PRATA / "mxmh_enriquecido.parquet", index=False)
    log.info("enriquecimento concluído: Parquets harmonizados gravados na Prata")


if __name__ == "__main__":
    from config import configurar_log
    configurar_log()
    main()
