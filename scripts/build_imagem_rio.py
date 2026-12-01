"""Gera a imagem de abertura do OpenLux: luz noturna do estado do Rio de Janeiro.

Derivado do composto anual VJ146A4 (NOAA-20, VIIRS, NASA LAADS DAAC),
tile h13v11, DOI 10.5067/VIIRS/VJ146A4.002. Os arquivos brutos NÃO são
publicados; só a imagem renderizada vai para web/img/.

Uso:
    python scripts/build_imagem_rio.py [ano]

Lê data/raw/VJ146A4/VJ146A4.A<ano>001.h13v11.*.h5 (não versionado).
"""

import glob
import sys
from pathlib import Path

import h5py
import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent
BRUTOS = RAIZ / "data" / "raw" / "VJ146A4"
SAIDA = RAIZ / "web" / "img" / "rio_noturno_2025.jpg"
GRADE = "HDFEOS/GRIDS/VIIRS_Grid_DNB_2d/Data Fields/"
CAMPO = "AllAngle_Composite_Snow_Free"

# Caixa do estado do Rio de Janeiro, com margem pequena
LAT_MIN, LAT_MAX = -23.5, -20.7
LON_MIN, LON_MAX = -44.95, -40.9

# Paleta do site: do fundo noturno (#060a16) ao amarelo claro (#fff4c2)
FUNDO = np.array([6, 10, 22], dtype=np.float32)
TOPO = np.array([255, 244, 194], dtype=np.float32)


def ler_tile(ano: int) -> np.ndarray:
    arquivos = sorted(glob.glob(str(BRUTOS / f"VJ146A4.A{ano}001.h13v11.*.h5")))
    if not arquivos:
        raise SystemExit(f"Tile VJ146A4 de {ano} não encontrado em {BRUTOS}")
    with h5py.File(arquivos[-1], "r") as f:
        campo = f[GRADE + CAMPO]
        dados = campo[...].astype("float32")
        fill = float(np.array(campo.attrs.get("_FillValue", -999.9)).ravel()[0])
        dados[dados == fill] = np.nan
        lat = f[GRADE + "lat"][...]
        lon = f[GRADE + "lon"][...]
    linhas = np.where((lat >= LAT_MIN) & (lat <= LAT_MAX))[0]
    colunas = np.where((lon >= LON_MIN) & (lon <= LON_MAX))[0]
    return dados[linhas.min(): linhas.max() + 1, colunas.min(): colunas.max() + 1]


def colorir(recorte: np.ndarray) -> np.ndarray:
    # Escala logarítmica até o percentil 99, para realçar a luz fraca do interior
    valido = recorte[np.isfinite(recorte)]
    teto = np.percentile(valido, 99)
    x = np.log1p(np.nan_to_num(recorte, nan=0.0).clip(min=0)) / np.log1p(teto)
    x = np.clip(x, 0, 1)[..., None]
    rgb = FUNDO + (TOPO - FUNDO) * x
    return rgb.astype("uint8")


def main() -> None:
    ano = int(sys.argv[1]) if len(sys.argv) > 1 else 2025
    recorte = ler_tile(ano)
    imagem = Image.fromarray(colorir(recorte), mode="RGB")
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    imagem.save(SAIDA, format="JPEG", quality=88, optimize=True)
    print(f"{SAIDA} {imagem.size[0]}x{imagem.size[1]} ({ano})")


if __name__ == "__main__":
    main()
