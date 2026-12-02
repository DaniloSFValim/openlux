"""Gera web/data/downloads/catalogo.json: inventário dos arquivos publicados, com SHA-256 calculado
a partir do próprio arquivo (nada é digitado à mão). Rodar depois de qualquer mudança em web/data.

Uso: python scripts/build_catalogo.py
"""
from __future__ import annotations

import json
from pathlib import Path
from openlux.io import sha256_file as sha256

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
LICENCA = {"id": "CC-BY-4.0", "url": "https://creativecommons.org/licenses/by/4.0/", "status": "confirmada pelo autor em 2026-11-25"}




def registro(caminho: Path, **campos) -> dict:
    return {
        "arquivo": caminho.relative_to(WEB).as_posix(),
        "bytes": caminho.stat().st_size,
        "sha256": sha256(caminho),
        "licenca": LICENCA["id"],
        **campos,
    }


def execucao(json_path: Path) -> dict:
    m = json.loads(json_path.read_text(encoding="utf-8"))
    run = m["meta"].get("run", {})
    return {"processado_utc": run.get("processed_utc"), "commit": run.get("code_commit"), "codigo_com_alteracoes_nao_commitadas": run.get("code_dirty")}


def main() -> None:
    itens = []
    dl = WEB / "data" / "downloads"
    itens.append(registro(dl / "openlux_municipios_snpp_serie.csv", titulo="Série anual por município (S-NPP)", tipo="CSV", fonte="NASA Black Marble VNP46A4 v2.0 (DOI 10.5067/VIIRS/VNP46A4.002)", unidade="nW·cm⁻²·sr⁻¹ (radiância média); fração adimensional", periodo="2012–2025", sistema_de_referencia="não se aplica (tabela)", situacao="publicado", execucao=execucao(WEB / "data" / "indicators.json")))
    itens.append(registro(dl / "openlux_municipios_snpp_resumo.csv", titulo="Resumo por município (S-NPP): população 2022, intensidade por habitante e tendências", tipo="CSV", fonte="NASA Black Marble VNP46A4; IBGE Censo 2022 (SIDRA 4709, v93)", unidade="mW·sr⁻¹ por habitante; nW·cm⁻²·sr⁻¹ por ano; p-valor adimensional", periodo="2012–2025 (janelas 2012–2021 e 2012–2025)", sistema_de_referencia="não se aplica (tabela)", situacao="publicado", execucao=execucao(WEB / "data" / "indicators.json")))
    itens.append(registro(WEB / "data" / "indicators.json", titulo="Indicadores municipais, S-NPP (JSON)", tipo="JSON", fonte="NASA Black Marble VNP46A4 v2.0; IBGE", unidade="nW·cm⁻²·sr⁻¹", periodo="2012–2025", sistema_de_referencia="não se aplica (JSON)", situacao="publicado", execucao=execucao(WEB / "data" / "indicators.json")))
    itens.append(registro(WEB / "data" / "indicators_noaa20.json", titulo="Indicadores municipais, NOAA-20 (JSON)", tipo="JSON", fonte="NASA Black Marble VJ146A4 v2.0 (DOI 10.5067/VIIRS/VJ146A4.002); IBGE", unidade="nW·cm⁻²·sr⁻¹", periodo="2018–2025", sistema_de_referencia="não se aplica (JSON)", situacao="publicado", execucao=execucao(WEB / "data" / "indicators_noaa20.json")))
    itens.append(registro(WEB / "data" / "municipios.geojson", titulo="Limites dos 92 municípios (GeoJSON)", tipo="GeoJSON", fonte="IBGE, Malha Municipal Digital 2024 (RJ)", unidade="graus decimais", periodo="malha 2024", sistema_de_referencia="WGS 84 (EPSG:4326) por convenção do GeoJSON (RFC 7946); o SIRGAS 2000 difere por poucos metros", situacao="publicado", execucao=None))
    itens.append(registro(dl / "openlux_municipios_noaa20_serie.csv", titulo="Série anual por município (NOAA-20, sensor primário)", tipo="CSV", fonte="NASA Black Marble VJ146A4 v2.0 (DOI 10.5067/VIIRS/VJ146A4.002)", unidade="nW·cm⁻²·sr⁻¹ (radiância média); fração adimensional", periodo="2018–2025", sistema_de_referencia="não se aplica (tabela)", situacao="publicado", execucao=execucao(WEB / "data" / "indicators_noaa20.json")))
    itens.append(registro(dl / "openlux_municipios_noaa20_resumo.csv", titulo="Resumo por município (NOAA-20): tendência 2018–2025 e variação", tipo="CSV", fonte="NASA Black Marble VJ146A4 v2.0; IBGE", unidade="nW·cm⁻²·sr⁻¹ por ano; p-valor adimensional; variação em %", periodo="2018–2025", sistema_de_referencia="não se aplica (tabela)", situacao="publicado", execucao=execucao(WEB / "data" / "indicators_noaa20.json")))
    for sensor, produto, per in (("snpp", "VNP46A4", "2012–2025"), ("noaa20", "VJ146A4", "2018–2025")):
        itens.append(registro(dl / f"openlux_percentis_pixels_{sensor}.csv", titulo=f"Percentis P75, P90 e P95 dos pixels por município e ano ({sensor.upper().replace('NOAA20', 'NOAA-20')})", tipo="CSV", fonte=f"NASA Black Marble {produto}", unidade="nW·cm⁻²·sr⁻¹ (quantil inferior ponderado pela cobertura dos pixels válidos; qualidade 0; terra)", periodo=per, sistema_de_referencia="não se aplica (tabela)", situacao="publicado", execucao=execucao(WEB / "data" / ("indicators.json" if sensor == "snpp" else "indicators_noaa20.json"))))
    itens.append(registro(dl / "openlux_pixels_municipio_noaa20.csv", titulo="Contagem de pixels por classe de luz e município (NOAA-20, 2018–2025)", tipo="CSV", fonte="NASA Black Marble VJ146A4 v2.0 (DOI 10.5067/VIIRS/VJ146A4.002); malha IBGE 2024; gerado por scripts/build_web_pixel_stats.py", unidade="contagem de pixels (classes 2 a 7 de luz; sem valor de radiância)", periodo="2018–2025", sistema_de_referencia="não se aplica (tabela); contagem pelo centro do pixel dentro do polígono", situacao="publicado", execucao=None))
    itens.append(registro(dl / "openlux_tendencia_pixels_noaa20_2018_2025.csv", titulo="Contagem de pixels com aumento ou redução significativa por município (NOAA-20, 2018–2025)", tipo="CSV", fonte="NASA Black Marble VJ146A4 v2.0; grade de mudança publicada; gerado por scripts/build_web_pixel_stats.py", unidade="contagem de pixels", periodo="2018–2025", sistema_de_referencia="não se aplica (tabela); contagem pelo centro do pixel", situacao="publicado", execucao=None))
    itens.append(registro(dl / "openlux_area_urbana_municipio_2019.csv", titulo="Área urbanizada por município (2019): área municipal, área urbana e fração urbana", tipo="CSV", fonte="IBGE, Diretoria de Geociências, Coordenação de Meio Ambiente, Áreas Urbanizadas do Brasil 2019; malha IBGE 2024. Gerado por scripts/build_areas_urbanizadas_rj.py", unidade="km² e fração adimensional (0 a 1)", periodo="referência 2019", sistema_de_referencia="SIRGAS 2000 (EPSG:4674); áreas calculadas em Albers (GRS80)", situacao="publicado", execucao=None))
    itens.append(registro(dl / "openlux_ucs_rj_cnuc_2025_08.geojson", titulo="Unidades de conservação do Rio de Janeiro (CNUC, 2025-08)", tipo="GeoJSON", fonte="MMA, Cadastro Nacional de Unidades de Conservação, conjunto 2025-08 (dados.mma.gov.br). Gerado por scripts/build_uc_poligonos_rj.py", unidade="graus decimais (simplificação 0,001°)", periodo="cadastro 2025-08", sistema_de_referencia="WGS 84 (EPSG:4326; origem SIRGAS 2000, EPSG:4674)", situacao="publicado (nomes conferidos no relatório oficial do CNUC, 2026-11-27)", execucao=None))
    itens.append(registro(dl / "openlux_cobertura_rj_mapbiomas_col11.csv", titulo="Cobertura e uso do solo do estado do Rio de Janeiro (MapBiomas Coleção 11, 1985–2025), por classe de nível 1", tipo="CSV", fonte="MapBiomas Brasil, Coleção 11, estatísticas por estado (brasil.mapbiomas.org/downloads/estatisticas/). Gerado por scripts/build_mapbiomas_rj.py", unidade="hectares e fração do estado", periodo="1985–2025", sistema_de_referencia="não se aplica (tabela de estatísticas)", situacao="publicado (estatística do estado; sem mapa municipal)", execucao=None))
    itens.append(registro(dl / "openlux_areas_urbanizadas_rj_2019.geojson", titulo="Áreas urbanizadas do estado do Rio de Janeiro (2019), simplificadas para mapa", tipo="GeoJSON", fonte="IBGE, Diretoria de Geociências, Coordenação de Meio Ambiente, Áreas Urbanizadas do Brasil 2019. Gerado por scripts/build_areas_urbanizadas_rj.py", unidade="graus decimais (simplificação 0,001°)", periodo="referência 2019", sistema_de_referencia="WGS 84 (EPSG:4674 declarado; SIRGAS 2000 difere por poucos metros)", situacao="publicado", execucao=None))
    itens.append(registro(dl / "openlux_uc_fracao_municipio_2025.csv", titulo="Fração da área municipal em unidades de conservação e radiância média 2025 (análise exploratória)", tipo="CSV", fonte="MMA, CNUC shp_cnuc_2025_08 (CC BY 4.0); IBGE, Malha Municipal Digital 2024; NASA Black Marble VJ146A4 (NOAA-20). Gerado por scripts/analise_areas_protegidas.py", unidade="km² e fração adimensional; radiância em nW·cm⁻²·sr⁻¹", periodo="2025", sistema_de_referencia="SIRGAS 2000 (EPSG:4674)", situacao="publicado", execucao=None))
    itens.append(registro(dl / "openlux_uc_controle_urbanizacao_2025.json", titulo="Controle de urbanização na associação entre unidades de conservação e radiância (2025): correlações de Spearman e parciais", tipo="JSON", fonte="MMA, CNUC 2025-08 (CC BY 4.0); IBGE, Áreas Urbanizadas 2019 e Malha 2024; NASA VJ146A4. Gerado por scripts/analise_controle_urbanizacao.py", unidade="coeficientes de correlação (adimensional)", periodo="2019 (urbana) e 2025 (radiância)", sistema_de_referencia="não se aplica (tabela)", situacao="publicado", execucao=None))
    itens.append(registro(dl / "openlux_uc_controle_urbanizacao_pixels_2025.json", titulo="Radiância de pixels dentro e fora de UCs, estratificada por urbanização (NOAA-20, 2025)", tipo="JSON", fonte="NASA Black Marble VJ146A4; MMA, CNUC 2025-08 (CC BY 4.0); IBGE, Áreas Urbanizadas 2019. Gerado por scripts/analise_controle_urbanizacao_pixels.py", unidade="nW·cm⁻²·sr⁻¹ (medianas e médias); contagens de pixels", periodo="2025", sistema_de_referencia="SIRGAS 2000 (EPSG:4674)", situacao="publicado", execucao=None))
    itens.append(registro(dl / "openlux_limites_municipais_rj.gpkg", titulo="Limites dos 92 municípios (GeoPackage, camada 'municipios')", tipo="GeoPackage", fonte="IBGE, Malha Municipal Digital 2024 (RJ), convertida de municipios.geojson", unidade="graus decimais", periodo="malha 2024", sistema_de_referencia="EPSG:4326 declarado no arquivo", situacao="publicado", execucao=None))
    itens.append(registro(dl / "metadata_noaa20.json", titulo="Metadados dos arquivos NOAA-20 (produto VJ146A4, licença, citação, ressalvas)", tipo="JSON", fonte="OpenLux", unidade="não se aplica", periodo="2018–2025", sistema_de_referencia="não se aplica", situacao="publicado", execucao=None))
    itens.append(registro(dl / "metadata.json", titulo="Metadados dos arquivos S-NPP (licença, citação, ressalvas)", tipo="JSON", fonte="OpenLux", unidade="não se aplica", periodo="2012–2025", sistema_de_referencia="não se aplica", situacao="publicado", execucao=None))
    doc = {
        "versao_software": "0.1.0",
        "licenca_dos_dados_derivados": LICENCA,
        "nota": "Os hashes são calculados sobre os arquivos publicados. 'codigo_com_alteracoes_nao_commitadas: true' indica que o pipeline rodou com alterações não commitadas: a reprodução exata depende de rerodar a partir de um commit limpo.",
        "arquivos": itens,
    }
    (dl / "catalogo.json").write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(itens)} arquivos inventariados em {dl / 'catalogo.json'}")


if __name__ == "__main__":
    main()
