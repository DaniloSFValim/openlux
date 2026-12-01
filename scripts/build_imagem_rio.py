"""Gera a imagem de abertura do OpenLux: luz noturna do estado do Rio de Janeiro.

Derivado do composto anual VJ146A4 (NOAA-20, VIIRS, NASA LAADS DAAC),
tile h13v11, DOI 10.5067/VIIRS/VJ146A4.002. Os arquivos brutos NÃO são
publicados; só a imagem renderizada vai para web/img/.

A imagem é recortada pelo contorno dos 92 municípios (web/data/municipios.geojson),
com escala, orientação e rótulos de cidades.

Uso:
    python scripts/build_imagem_rio.py [ano]

Lê data/raw/VJ146A4/VJ146A4.A<ano>001.h13v11.*.h5 (não versionado).
"""

import glob
import json
import math
import sys
from pathlib import Path

import h5py
import numpy as np
import shapely
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import shape
from shapely.ops import unary_union

RAIZ = Path(__file__).resolve().parent.parent
BRUTOS = RAIZ / "data" / "raw" / "VJ146A4"
CONTORNO = RAIZ / "web" / "data" / "municipios.geojson"
SAIDA = RAIZ / "web" / "img" / "rio_noturno_2025.jpg"
GRADE = "HDFEOS/GRIDS/VIIRS_Grid_DNB_2d/Data Fields/"
CAMPO = "AllAngle_Composite_Snow_Free"

# Caixa de busca (com margem) em torno do estado
LAT_MIN, LAT_MAX = -23.5, -20.7
LON_MIN, LON_MAX = -44.95, -40.9

# Rio e Niterói são vizinhos: o rótulo do Rio vai para a esquerda, o de Niterói desce
DESLOCAMENTO = {"Rio de Janeiro": ("esquerda", 0), "Niterói": ("direita", 20)}

CIDADES = ["Rio de Janeiro", "Niterói", "Campos dos Goytacazes",
           "Volta Redonda", "Petrópolis", "Angra dos Reis"]

# Paleta do site: do fundo noturno (#060a16) ao amarelo claro (#fff4c2)
FUNDO = np.array([6, 10, 22], dtype=np.float32)
FUNDO_RGB = (6, 10, 22)
TOPO = np.array([255, 244, 194], dtype=np.float32)
TEXTO = (238, 243, 251)
SUAVE = (159, 179, 207)
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTE_NEG = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def ler_tile(ano: int):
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
    r = slice(linhas.min(), linhas.max() + 1)
    c = slice(colunas.min(), colunas.max() + 1)
    return dados[r, c], lat[r], lon[c]


def contorno_estado():
    geo = json.loads(CONTORNO.read_text(encoding="utf-8"))
    return unary_union([shape(f["geometry"]) for f in geo["features"]])


def colorir(recorte: np.ndarray, dentro: np.ndarray) -> np.ndarray:
    # Escala logarítmica até o percentil 99 dentro do estado
    valido = recorte[dentro & np.isfinite(recorte)]
    teto = np.percentile(valido, 99)
    x = np.log1p(np.nan_to_num(recorte, nan=0.0).clip(min=0)) / np.log1p(teto)
    x = np.clip(x, 0, 1)[..., None]
    rgb = FUNDO + (TOPO - FUNDO) * x
    rgb[~dentro] = FUNDO
    return rgb.astype("uint8")


def pixel_de(lon_v, lat_v, lon, lat, W, H):
    x = (lon_v - lon[0]) / (lon[-1] - lon[0]) * (W - 1)
    y = (lat_v - lat[0]) / (lat[-1] - lat[0]) * (H - 1)
    return x, y


def anotar(img: Image.Image, geom, lon, lat) -> Image.Image:
    W, H = img.size
    fonte = ImageFont.truetype(FONTE, 24)
    fonte_neg = ImageFont.truetype(FONTE_NEG, 26)
    fonte_pequena = ImageFont.truetype(FONTE, 20)
    d = ImageDraw.Draw(img)

    # Rótulos das cidades: ponto representativo do polígono municipal
    geo = json.loads(CONTORNO.read_text(encoding="utf-8"))
    por_nome = {f["properties"]["NM_MUN"]: shape(f["geometry"]) for f in geo["features"]}
    for nome in CIDADES:
        p = por_nome[nome].representative_point()
        x, y = pixel_de(p.x, p.y, lon, lat, W, H)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=TEXTO)
        largura = d.textlength(nome, font=fonte)
        lado, dy = DESLOCAMENTO.get(nome, ("direita", 0))
        if lado == "esquerda" or x + 7 + largura > W - 8:
            tx = x - 7 - largura
        else:
            tx = x + 7
        d.text((tx, y - 9 + dy), nome, font=fonte, fill=TEXTO,
               stroke_width=4, stroke_fill=FUNDO_RGB)

    # Barra de escala de 100 km
    lat_media = math.radians(-22.3)
    km_por_pixel = abs(lon[1] - lon[0]) * 111.32 * math.cos(lat_media)
    comprimento = 100 / km_por_pixel
    bx, by = 24, H - 34
    d.line([bx, by, bx + comprimento, by], fill=TEXTO, width=3)
    d.line([bx, by - 5, bx, by + 5], fill=TEXTO, width=2)
    d.line([bx + comprimento, by - 5, bx + comprimento, by + 5], fill=TEXTO, width=2)
    d.text((bx, by - 24), "100 km", font=fonte_pequena, fill=SUAVE)

    # Orientação norte
    nx, ny = W - 34, 44
    d.polygon([(nx, ny - 16), (nx - 7, ny + 8), (nx + 7, ny + 8)], fill=TEXTO)
    d.text((nx - 5, ny - 40), "N", font=fonte_neg, fill=TEXTO)
    return img


def main() -> None:
    ano = int(sys.argv[1]) if len(sys.argv) > 1 else 2025
    recorte, lat, lon = ler_tile(ano)
    H, W = recorte.shape

    # Máscara do estado: pixel dentro de algum dos 92 municípios
    geom = contorno_estado()
    lon_g, lat_g = np.meshgrid(lon, lat)
    dentro = shapely.contains_xy(geom, lon_g, lat_g)

    rgb = colorir(recorte, dentro)
    img = Image.fromarray(rgb, mode="RGB")
    img = anotar(img, geom, lon, lat)

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    img.save(SAIDA, format="JPEG", quality=88, optimize=True)
    print(f"{SAIDA} {img.size[0]}x{img.size[1]} ({ano}), pixels no estado: {dentro.mean():.3f}")


if __name__ == "__main__":
    main()
