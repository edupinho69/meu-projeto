from pathlib import Path
import pandas as pd
from data_profiling import ProfileReport

from config import BRONZE as DADOS_BRONZE, RELATORIOS
BRONZE = DADOS_BRONZE / "musica"
PADRAO = "music_*.csv"

#Funcao responsavel por pegar a versao mais recente do CSV presente na camada BRONZE
def mais_recente():
    arquivos = sorted(BRONZE.glob(PADRAO))
    if not arquivos:
        raise FileNotFoundError("bronze vazia")
    return arquivos[-1]

#Funcao responsavel por criar o arquivo HTML com os dados atraves do ProfileReport
def gerar(caminho):
    df = pd.read_csv(caminho)
    perfil = ProfileReport(df, title=caminho.name)
    RELATORIOS.mkdir(exist_ok=True)
    saida = RELATORIOS / f"{caminho.stem}.html"
    perfil.to_file(saida)
    return saida


def main():
    caminho = mais_recente()
    print("perfilando:", caminho.name)
    print(gerar(caminho))


if __name__ == "__main__":
    main()
