# OpenLux 2.0 — plano mestre de desenvolvimento

Arquivo central de acompanhamento. Atualizar a cada fase concluída. Antes de cada sessão, ler este
arquivo, `CHANGELOG.md` e `docs/DECISIONS.md` e continuar a partir da última tarefa concluída.

Atualizado em 2026-11-26 (revisão de pendências: ver seção 11). Data de referência do diagnóstico: 2026-11-25. Branch de trabalho: `claude/happy-goodall-c12zd5`,
sincronizada com `main` em `9e8f11b` (PR #26 mergeado).

## 1. Objetivo

Transformar o OpenLux em um observatório científico de luminosidade noturna do Estado do Rio de
Janeiro (92 municípios, 2012–2025): dados reproduzíveis, metodologia transparente, interface
profissional e publicação acadêmica. Não é uma plataforma genérica de geoprocessamento.

Identificadores preservados (não alterar): DOI da versão 0.1.0 `10.5281/zenodo.24510755`; concept DOI
`10.5281/zenodo.24510754`; ORCID `0009-0009-7250-6151`.

## 2. Arquitetura atual (verificada no repositório)

| Área | Situação | Onde |
|---|---|---|
| Núcleo científico (Python) | Módulos de leitura HDF5, grade, máscaras, agregação zonal, tendência, qualidade, setores, proveniência | `src/openlux/` (18 módulos) |
| Scripts de aquisição e processamento | Download Black Marble, IBGE, setores; execução anual, setores, validação, geração da web | `scripts/` (18 scripts) |
| Dados brutos | 7,0 GB em `data/raw/` (VNP46A4, VJ146A4, VNP46A3, VJ146A3, IBGE). **Fora do git** (`.gitignore`) | local |
| Saídas intermediárias | `outputs/` (2,1 MB): anual, setores, sensores, mensal, validação. **Fora do git**, exceto `.gitkeep` | local |
| Metadados de proveniência | URL, tamanho e SHA-256 das entradas | `data/metadata/downloads/*.json` (versionado) |
| Dados publicados | Indicadores JSON, GeoJSON municipal, pixels por ano (classes 2–7), downloads CSV | `web/data/` (versionado, 16 MB) |
| Interface | HTML/CSS/JS estático, Leaflet 1.9.4 local, gráficos SVG próprios | `web/` |
| Publicação | Cloudflare Workers Static Assets, `assets.directory = ./web`, CSP e cabeçalhos em `web/_headers` | `wrangler.jsonc` |
| Testes | 27 arquivos; navegador via Playwright (Chromium do sistema) | `tests/` |
| Documentação | README, METHODOLOGY (546 linhas), DECISIONS (373), AUDITORIA_2_0, CHANGELOG, DICIONARIO_DE_DADOS, LICENSING, DEPLOYMENT, FIELD_VALIDATION, PUBLICATION, REFERENCES | raiz e `docs/` |

Seis áreas pedidas pela especificação (Observatório, Explorador, Laboratório, Ambiental, Dados
abertos, Ciência e metodologia). Situação atual:

| Área pedida | Situação |
|---|---|
| Observatório (página inicial) | Parcial: `index.html` com ranking e gráfico do NOAA-20 |
| Explorador geográfico | Parcial: `explorar.html` com camadas, sensor, animação, cartão e desenho de área |
| Laboratório de análises | Não existe |
| Observatório ambiental | Não iniciado (depende de fontes verificadas) |
| Dados abertos | Parcial: `dados.html` com CSV e metadados; sem GeoJSON, GeoPackage nem hashes na página |
| Ciência e metodologia | Parcial: `sobre.html`, `METHODOLOGY.md`, `DECISIONS.md` |

Navegação atual: Início, Explorar o mapa, Roteiros, Baixar dados, Sobre e métodos. **Diverge** da
estrutura de seis áreas da especificação (ver conflitos, seção 5).

## 3. Decisões técnicas vigentes

Fonte de verdade: `docs/DECISIONS.md`. Resumo das que governam o 2.0:

- **Sensor primário para análise:** NOAA-20 (VJ146A4), decisão do responsável em 2026-11-25 (DECISIONS §15).
- **Sensor de continuidade:** S-NPP (VNP46A4), 2012–2025. Mantido, com aviso de ruído a partir de 2022.
- **Mapa padrão:** NOAA-20, desde a sessão de 2026-11-25 (pedido do responsável). **Conflita com DECISIONS §15**, ver seção 5.
- **Camada municipal:** NOAA-20 por padrão (2018–2025); S-NPP por `?s=snpp`. Trocar de sensor recarrega a página.
- **Agregação:** cobertura fracionária por pixel (exactextract), sem reamostragem.
- **Área dos pixels:** elipsoide WGS84, fórmula exata.
- **Indicadores:** intensidade radiante aparente (nW·sr⁻¹), não emissão total; intensidade por habitante só em 2022.
- **Tendência:** Theil–Sen e Kendall, mínimo de 8 anos válidos, janelas declaradas.
- **Não implementado por decisão:** IMLN (proposta futura, sem fundamentação suficiente).

## 4. Fases

Estados: NÃO INICIADO · EM ANDAMENTO · CONCLUÍDO · BLOQUEADO · VALIDAR CIENTIFICAMENTE.

### Fase A — Diagnóstico consolidado

| Tarefa | Estado | Evidência |
|---|---|---|
| Ler README, METHODOLOGY, DECISIONS, AUDITORIA_2_0, CHANGELOG | CONCLUÍDO | Leitura integral do README e da auditoria; METHODOLOGY e DECISIONS lidos por seção |
| Ler CITATION.cff e .zenodo.json | CONCLUÍDO | Existem; ORCID e DOIs conferidos (seção 6) |
| Examinar pyproject.toml e wrangler.jsonc | CONCLUÍDO | `version = 0.1.0`; dependências sem versão mínima; `previews: {}` |
| Inspecionar módulos Python e scripts | CONCLUÍDO (estrutural) | Lista em seção 2; funções específicas não reauditadas nesta fase |
| Examinar dados publicados e metadados | CONCLUÍDO | 92 feições em `municipios.geojson`, `CD_MUN` único; CRS não declarado (padrão RFC 7946, WGS84) |
| Examinar interface web | CONCLUÍDO (estrutural) | 5 páginas, 9 módulos JS, `_headers` com CSP estrita |
| Examinar testes e rodar a suíte | CONCLUÍDO | `pytest tests`: 226 passam, 1 pulado (teste contra o site remoto, exige `OPENLUX_URL`) |
| Histórico e branches | CONCLUÍDO | `main` = `9e8f11b`; branch de trabalho sincronizada; PRs #1–#26 |
| Verificar produtos VIIRS na documentação da NASA | **EM ANDAMENTO / parcial** | Ver seção 5.2 |
| Classificar arquivos (preservar / corrigir / descartar) | CONCLUÍDO | Seção 6 |
| Criar este plano | CONCLUÍDO | Este arquivo |

### Fase B — Saneamento

| Tarefa | Estado |
|---|---|
| Remover `web/data/downloads/revisao_noaa20/` da pasta pública (P1) | CONCLUÍDO. Movido para `data/revisao/noaa20/` com `git mv`. Teste de guarda em `tests/test_web_noaa20.py` |
| Atualizar `docs/DECISIONS.md` §15 com addendum (K1) | CONCLUÍDO. Addendum §15.1 |
| Atualizar `docs/AUDITORIA_2_0.md`: A2 e A7 (K2, K3) | CONCLUÍDO |
| Verificar o build de produção a partir de `main` (P2) | CONCLUÍDO (2026-11-26). O conteúdo publicado confere com o repositório: `tests/test_deploy_publicado.py` com `OPENLUX_URL=https://openlux.labdados.org`, 252 passam. O log do Cloudflare continua sem acesso; a verificação foi feita pelo conteúdo |
| Gerar lock file de dependências Python (P5) | CONCLUÍDO. `requirements-lock.txt` (104 pacotes, ambiente de referência, Python 3.13.18) |
| Fixar versões mínimas em `pyproject.toml` (P5) | CONCLUÍDO. Mínimos = versões aprovadas na suíte |

### Fase C — Núcleo científico

| Tarefa | Estado |
|---|---|
| Confirmar unidades, máscaras e camadas do VJ146A4 e VNP46A4 no guia oficial | CONCLUÍDO (2026-11-26) pelo *Black Marble User Guide (Collection 2.0)*, out/2024, enviado pelo responsável. Confirmado: unidade nW·cm⁻²·sr⁻¹ (Tabela 11); camadas `AllAngle_Composite_Snow_Free`, `_Num`, `_Quality`, `_Std`, `Land_Water_Mask`, `DNB_Platform` (Tabela 11); fill −999,9 em float32 (Tabelas 5, 8, 11); Quality 00 = boa (>3 observações), 01 = ruim (≤3), 02 = preenchida, 255 = fill (Tabela 12); Land_Water_Mask: códigos 0, 1 e 5 do código (`DEFAULT_LAND_CODES`) correspondem a terra/deserto, terra e costeiro (bits 1–3 da Tabela 6, citada pelo guia) |
| Verificar a nota da NASA sobre v1.0 do S-NPP (alerta 171686) | BLOQUEADO. O guia (out/2024) não trata do alerta nem das notas da v2.0 de 2025 |
| Investigar a degradação do DNB do S-NPP descrita nas notas da v2.0 | VALIDAR CIENTIFICAMENTE. O guia (out/2024) não descreve a degradação |
| Verificar se os valores VIIRS podem exceder 6553,5 nW·cm⁻²·sr⁻¹ (mudança para ponto flutuante na v2.0) e se o pipeline trata isso | CONCLUÍDO (2026-11-26). Arquivos verificados (um por sensor): VJ146A4 e VNP46A4 têm radiância em float32, `_FillValue` −999,9 e `scale_factor` 1; `src/openlux/io.py` lê em float32 sem limite de 16 bits. Não há truncamento. Amostra: máximo 2280,98 no tile h13v11 do NOAA-20 (apenas um tile verificado) |
| Confirmar SIRGAS 2000 como referência e medir a diferença para WGS84 (hoje é premissa, DECISIONS §1) | CONCLUÍDO PARCIAL (2026-11-26). O registro do EPSG para EPSG:4674→4326 (pyproj 3.8.0) tem uma única operação: “SIRGAS 2000 to WGS 84 (1)”, tipo noop, com acurácia declarada de 1,0 m e sem grade. Logo, a diferença é uma premissa com incerteza declarada de até 1 m, não uma medição. Medir com grade oficial exigiria fonte verificada (não feito) |
| Revisar agregação municipal (interseção de pixels com a malha) | CONCLUÍDO (2026-11-26, revisão por leitura de `src/openlux/zonal.py`). Pesos = cobertura exactextract; pixels inválidos saem do numerador e do denominador; a área dos pixels é indexada pela linha correta (`cell // ncols`); CRS dos polígonos é verificado. Suíte completa: 448 passam, 2 pulados |
| Reprodutibilidade: executar o pipeline a partir de `data/raw/` e comparar hashes do Apêndice C | PARCIAL. NOAA-20 reproduzido em 2026-11-26 (ver Fase D/catálogo). S-NPP e o Apêndice C não verificados nesta revisão (pipeline completo sobre 7 GB não rodado) |
| Percentis P75/P90/P95 e área acima de limiares | CONCLUÍDO para os percentis (publicados, ver “Pendências aprovadas”). Área acima de limiares: ver a linha de Fase D (`frac_above`) |

### Fase D — Nova interface

Atualizado em 2026-11-26. A interface anterior foi removida (commit `7d31fb0`) e reconstruída a partir do protótipo aprovado (`docs/referencia/`). Testes de navegador: `tests/test_web_explorador.py`, `tests/test_web_paginas.py`, `tests/test_web_municipios.py` (224 testes no total, todos passando).

| Tarefa | Estado |
|---|---|
| Identidade visual (tema escuro, dourado, base do protótipo) | CONCLUÍDO nas páginas atuais (`web/css/prototipo.css`, `web/css/paginas.css`). |
| Observatório (página inicial): indicadores estaduais, evolução NOAA-20 com S-NPP tracejado, maiores e menores, distribuição, variação 2018→2025, pixels iluminados, ranking com busca, mapa dos 92 municípios com acesso ao explorador | CONCLUÍDO. `web/index.html`, `web/js/observatorio.js`. Testes: `tests/test_web_paginas.py`. |
| Explorador geográfico: mapa estadual, coroplético por ano, mapa de pixels por classe, gaveta de camadas, cartão municipal, link compartilhável | CONCLUÍDO. `web/explorar.html`, `web/js/explorador.js`. Testes: `tests/test_web_explorador.py`. |
| Lente de comparação entre dois anos (9.6) | CONCLUÍDO no explorador (`explorar.html`, parâmetros `lente` e `lx`). Troca de sensor mantém a lente. Lente por pixel: com a camada de pixels ligada, a esquerda mostra as classes do ano da lente. A página `comparar.html` foi removida. |
| Laboratório de análises (10.1 e 10.3, municipal): até três municípios, médias, medianas, percentis dos pixels, posição, evolução, distribuição, caixa, tendência com definição de cada indicador | CONCLUÍDO (`web/laboratorio.html`). Testes: `tests/test_web_paginas.py`. Mapa de diferenças municipal 2018→2025 concluído. Tendência por pixel (contagem de pixels com aumento ou redução significativa) e percentual de pixels acima de limiares concluídos, NOAA-20, com definição de cada indicador (`scripts/build_web_pixel_stats.py`). Comparação entre municípios por pixel: os três municípios escolhidos mostram esses percentuais lado a lado. |
| Observatório ambiental (Fase 7) | PARCIAL. `web/ambiental.html` mostra o estado de cada camada e licença. Nenhum resultado é publicado. Camadas bloqueadas (ver Fase 7). |
| Dados abertos (Fase 8) | CONCLUÍDO nesta parte: catálogo com SHA-256, licença, citação, níveis de dados (`web/dados.html`). Relatórios de qualidade: CONCLUÍDO (2026-11-26, `scripts/build_relatorio_qualidade.py` → `web/qualidade.html`, 11/11 verificações passam, linkado em `dados.html`). |
| Metodologia (Fase 10) | CONCLUÍDO nesta parte (`web/metodologia.html`): produtos, máscaras, agregação, limitações, o que não mede. Validação em campo: NÃO REALIZADA (protocolo proposto). |
| Páginas municipais (Fase 9) | CONCLUÍDO para os 92 municípios (`web/municipio/`, `web/municipios.html`), gerado por `scripts/build_web_municipios.py`. |

### Fase 7 (prompt) — Observatório ambiental

| Tarefa | Estado | Evidência / bloqueio |
|---|---|---|
| Áreas urbanizadas (IBGE 2019) para radiância urbana × rural | BLOQUEADO | Arquivo acessível (`AreasUrbanizadas2019_Brasil.zip`, 38 MB, `geoftp.ibge.gov.br`). Licença **não verificada**: a busca não achou termo de uso para os dados; o portal do IBGE recusa acesso automatizado (403). Precisa de conferência pelo responsável no portal, como foi feito para o SIDRA |
| Unidades de conservação (ICMBio / CNUC) | BLOQUEADO | ICMBio: licença CC BY-ND 3.0, que proíbe derivados (DECISIONS §2). CNUC: caminho de download não localizado |
| Uso e cobertura do solo (MapBiomas) | BLOQUEADO | Termos inconsistentes entre páginas: CC BY-SA em umas e CC BY em outras. Se CC BY-SA, os derivados teriam licença de compartilhamento igual, em conflito com a CC BY 4.0 dos dados derivados do projeto. Decisão do responsável |
| Hidrografia, corpos d'água, áreas costeiras | NÃO INICIADO | Sem fonte verificada |
| INEA (unidades estaduais) | BLOQUEADO | Três hosts sem conexão (HTTP 000); nova tentativa agendada |
| Módulo na página (exploratório, sem atribuição de efeitos) | NÃO INICIADO | Depende das camadas acima |

Decisões do responsável necessárias: (1) confirmar a licença das áreas urbanizadas do IBGE no portal;
(2) decidir se o MapBiomas entra, sabendo que a versão CC BY-SA pode exigir mudar a licença dos dados derivados;
(3) indicar outra fonte oficial de unidades de conservação com licença que permita derivados.

### Fase 8 (prompt) — Dados abertos

| Tarefa | Estado | Evidência |
|---|---|---|
| Catálogo de arquivos com SHA-256, tamanho, unidade, período, sistema de referência e licença | CONCLUÍDO (7 arquivos) | `scripts/build_catalogo.py` → `web/data/downloads/catalogo.json`; testes em `tests/test_catalogo.py` (hashes recalculados sobre os arquivos) |
| GeoPackage dos 92 limites municipais | CONCLUÍDO | `web/data/downloads/openlux_limites_municipais_rj.gpkg` (92 feições, EPSG:4326 declarado) |
| Página de dados lista o catálogo | CONCLUÍDO | `web/dados.html` + `web/js/dados.js` |
| Licença corrigida na página de dados (estava "proposta") | CONCLUÍDO | confirmada pelo autor em 2026-11-25 |
| CSV do NOAA-20 (série e resumo) | PUBLICADO (aprovado pelo responsável) | `web/data/downloads/openlux_municipios_noaa20_*.csv`, no catálogo |
| Reprodutibilidade do NOAA-20 | CONCLUÍDO (2026-11-26) | Rerodado a partir de commit limpo (`7380064`): as saídas anuais saem byte a byte iguais às anteriores; `indicators_noaa20.json` tem o mesmo conteúdo fora de `meta.run`. Registro agora com `code_dirty: false` |
| SIRGAS 2000 nos produtos geográficos | NÃO MEDIDO | A medição com pyproj deu 0 m, mas a transformação usada é nula (sem grade de correção), então o número não vale. A diferença entre os datums não foi quantificada; a frase "poucos metros" continua sem verificação |
| Dicionário de dados linkado | CONCLUÍDO |
| Turf (~530 KB) carregado só quando o leitor usa "Desenhar uma área" (auditoria A9) | CONCLUÍDO. Visita comum ao mapa: zero requisições ao Turf; verificado no Chromium |
| Saturação de `pop_lit` (0,96–1,00) (auditoria A5) | DOCUMENTADO. Não usar como manchete (já registrado na auditoria) | Link em `web/dados.html`. Relatórios de qualidade publicados: CONCLUÍDO (`web/qualidade.html`) |

### Fase 7: análise exploratória de áreas protegidas (2026-11-26)

| Item | Resultado |
|---|---|
| Fonte | CNUC (MMA), `shp_cnuc_2025_08.zip`, CC BY (licença lida na página do conjunto); 3122 feições, 508 UCs tocam o estado |
| Script | `scripts/analise_areas_protegidas.py` → `outputs/ambiental/` (NÃO publicado, aguarda revisão) |
| Fração da área municipal em UC x radiância média 2025 (NOAA-20, 92 municípios) | rho de Spearman = 0,32 (p = 0,002). Associação exploratória, não causal |
| Área do município x radiância | rho = -0,43. Área do município não explica a fração em UC (rho = 0,02) |
| Radiância dos pixels dentro x fora das UCs (2025, qualidade 0, dentro do estado) | média 2,14 dentro e 4,56 fora (nW·cm⁻²·sr⁻¹). Mediana 0 nos dois casos: a maioria dos pixels é escura |
| Limitação principal | Urbanização não controlada: a camada de áreas urbanizadas do IBGE está bloqueada por licença. A associação pode refletir urbanização |
| Paracambi (99,9 % em UC) | Resolvido. Soma das áreas das UCs = 259,9 km² vs área municipal de 190,9 km²: sobreposição real (APA do Rio Guandu cobre 189,7 km² do município). A análise usa a união, sem dupla contagem; 99,9 % está correto |
| Qualidade dos dados | Nomes das UCs no `.dbf` com codificação danificada. Correção parcial em `outputs/ambiental/cnuc_2025_08_atributos_corrigidos.csv` (ex.: "ÃREA DE PROTEÃÃO" continua). Não usar nomes até conferir no site oficial do CNUC. A análise usou só geometria e códigos |

Para publicar, é preciso revisão do responsável e controle da urbanização (depende da licença do IBGE).

### Verificação de licenças para a Fase 7 (2026-11-26)

| Fonte | Evidência | Situação |
|---|---|---|
| MapBiomas, coleção Brasil | Print de [brasil.mapbiomas.org](https://brasil.mapbiomas.org/) (rodapé): "Os dados do MapBiomas são de uso público, aberto e gratuito mediante referência. CC BY 4.0" | VERIFICADA para a coleção do Brasil (CC BY 4.0, compatível com a licença dos derivados). Ressalva: [MapBiomas Amazônia](https://amazonia.mapbiomas.org/terms-of-use/) diz CC BY-SA. Não usar a coleção Amazônia sem nova verificação |
| IBGE, áreas urbanizadas 2019 | [Termo de Uso do Portal do IBGE](https://www.ibge.gov.br/) (versão 1, 11/03/2024): trata de privacidade, cookies e sigilo estatístico, sem licença de dados geocientíficos. [Nota técnica (liv101973)](https://biblioteca.ibge.gov.br/visualizacao/livros/liv101973_notas_tecnicas.pdf) lida localmente: única menção é "© IBGE. 2022", sem licença | NÃO VERIFICADA. Só copyright. Precisa de licença do produto na página do IBGE ou permissão escrita |
| CNUC (MMA) | [Conjunto Unidades de Conservação, dados.mma.gov.br](https://dados.mma.gov.br/dataset/unidadesdeconservacao): seção "Licença" = "Creative Commons Atribuição" (link para opendefinition cc-by). Lido em 2026-11-26 | VERIFICADA (CC BY). Metadados do SNIRH retornaram 403 e não foram lidos |
| INDE / visualizador | [visualizador.inde.gov.br](https://visualizador.inde.gov.br/). Busca não achou termo de uso dos dados | NÃO VERIFICADA. Visualizador não serve como fonte de dados |
| ICMBio | CC BY-ND 3.0 (DECISIONS §2) | Proíbe derivados |

Fase 7: MapBiomas Brasil autorizado pelo responsável (CC BY 4.0) e UCs do CNUC verificadas (CC BY). Áreas urbanizadas do IBGE seguem bloqueadas por falta de licença. Próximo passo: baixar o polígono mais recente do CNUC e a cobertura do MapBiomas Brasil para o RJ.

### Pendências aprovadas (2026-11-26)

| Tarefa | Estado | Evidência |
|---|---|---|
| Quantis P75, P90 e P95 dos pixels válidos, por município e ano | PUBLICADO (aprovado em 2026-11-26): `web/data/downloads/openlux_percentis_pixels_{snpp,noaa20}.csv` | `src/openlux/pipeline.py::percentile_table`, `zonal.py` (quantil inferior ponderado pela cobertura, mesma regra da mediana). `scripts/run_percentiles.py` → `outputs/percentiles/annual_percentiles_{snpp,noaa20}.csv` (1288 e 736 linhas). Checagens: P75 ≤ P90 ≤ P95 e dentro do intervalo dos pixels válidos. Não publicado |
| Testes dos quantis | CONCLUÍDO | Valores calculados à mão em `tests/test_zonal.py` |

### Fase E — Recursos avançados

Atualizado em 2026-11-26. Comparação entre dois anos: concluída no explorador (lente). Comparação municipal até três: concluída no laboratório. Relatórios PDF municipais: concluídos (92). URLs compartilháveis: concluídas no explorador e no laboratório (parâmetros de município, ano, sensor e lente). Galeria de capturas: concluída (13 capturas reais). Camadas GIS para download: NÃO INICIADO.

### Fase F — Qualidade e publicação

Atualizado em 2026-11-26. Testes automatizados: 224 (inclui navegação). GitHub Actions: `.github/workflows/testes.yml` existe e roda a suíte. Proteção de branch: NÃO INICIADO (requer administrador). Capturas reais: CONCLUÍDO (`docs/screenshots/openlux-2.0/`). Zenodo e nova versão: pendentes de decisão e de publicação manual pelo responsável. PR #36 permanece em draft; merge depende de decisão explícita do responsável.

## 5. Conflitos entre documentação e código, e problemas

### 5.1 Conflitos

| ID | Conflito | Verificação | Ação |
|---|---|---|---|
| K1 | DECISIONS §15 diz "S-NPP continua sendo o mapa padrão". O código e o CHANGELOG mostram NOAA-20 como padrão desde 2026-11-25. | `web/js/app.js` (`sk0` padrão `noaa20`), `web/explorar.html` | Fase B: addendum em §15 registrando a decisão do responsável |
| K2 | AUDITORIA A2 diz que não existe CHANGELOG. O arquivo existe. | `git ls-files CHANGELOG.md` | Fase B: atualizar a auditoria |
| K3 | AUDITORIA A7 diz que a gaveta do mapa não passa na suíte. Hoje a suíte passa (226). | pytest | Fase B: atualizar a auditoria |
| K4 | AUDITORIA §5 item 1 pede alinhar código e documentação após a decisão C1. K1 é o que falta disso. | — | Fase B (igual a K1) |
| K5 | Especificação de referência descrevia o VNP46A4 como 500 m. O produto e a grade são 15″ (≈ 460 m). | `web/data/pixels/meta.json` | Registrar no dicionário de dados (já listado na auditoria A1) |

### 5.2 Verificação na documentação da NASA

Fontes lidas por busca e pelo agente de leitura web (2026-11-25):

| Afirmação | Situação | Fonte |
|---|---|---|
| Produto VJ146A4: NOAA-20, anual, 15″, Linear Lat Lon Grid, Global | **Confirmado** | https://ladsweb.modaps.eosdis.nasa.gov/missions-and-measurements/products/VJ146A4 |
| Produto VNP46A4: Suomi-NPP, anual, 15″ | **Confirmado** | https://ladsweb.modaps.eosdis.nasa.gov/missions-and-measurements/products/VNP46A4 |
| Início da série: VJ146A4 em 2018-01-01; VNP46A4 em 2012-01-01 | **Confirmado** (fim da série não encontrado) | mesmas páginas |
| Versão 2.0 (DOI .002) usada pelo projeto | **Confirmado** nas páginas dos produtos | mesmas páginas; "NPP and JPSS1 VIIRS data 2.0 (ArchiveSet 5200)" |
| Ponto flutuante na v2.0; valores podem exceder 6553,5 nW·cm⁻²·sr⁻¹ | **Confirmado** (nota de mudanças) | páginas dos produtos |
| Degradação do DNB do S-NPP após o lançamento; NOAA-20 estável; correção espectral aplicada ao S-NPP na v2.0 | **Confirmado** como declaração da NASA (página do VNP46A4); método e coeficientes **não encontrados** no guia | página do VNP46A4, item 4 de mudanças |
| Unidade nW·cm⁻²·sr⁻¹ | **Confirmado** no guia Collection 2.0 (Tabela 11) | guia PDF (out/2024) |
| Nomes de camadas (`AllAngle_Composite_Snow_Free`), códigos de máscara de terra/água, códigos de qualidade do produto anual | **Confirmados** no guia Collection 2.0 (Tabelas 11, 12 e 6) | guia PDF (out/2024) |
| Alerta 171686 (produção do S-NPP v1.0 encerrada em 31/01/2025) se aplica à v2.0? | **Não resolvido**. A página do alerta não abriu; o índice mostra títulos de alertas v2.0 em 2025 | https://ladsweb.modaps.eosdis.nasa.gov/alerts-and-issues/171686 |

Consequência: as unidades, as máscaras e as camadas usadas pelo pipeline **não podem ser declaradas
confirmadas pela documentação oficial** até que o guia seja lido. Isto é um bloqueio de Fase C, não de
Fase A. Solução: o responsável baixa o PDF `BlackMarbleUserGuide_Collection2.0.pdf` e o envia, ou
abre o guia no navegador e confirma as três informações.

### 5.3 Problemas identificados (Fase A)

| ID | Gravidade | Problema | Onde |
|---|---|---|---|
| P1 | Alto | Pasta pública `web/` contém arquivos de revisão (`revisao_noaa20/`). Viola a Fase 8 e a Regra 9. | `web/data/downloads/revisao_noaa20/` |
| P2 | Alto | Build de produção não verificado. Uma sonda de `openlux.labdados.org` logo após o merge não encontrou `indicators_noaa20.json` (404). Pode ser atraso de deploy ou deploy não disparado por `main`. | Cloudflare |
| P3 | Alto | Unidades, máscaras e camadas não confirmadas na documentação oficial (seção 5.2). | pipeline e metodologia |
| P4 | Médio | Dependência de dados brutos de 7 GB fora do repositório, sem guia de reprodução executável. | `data/raw/`, `outputs/` |
| P5 | Médio | Sem lock file; `pyproject.toml` sem versões mínimas. | `pyproject.toml` |
| P6 | Médio | Sem GitHub Actions e sem proteção de branch. | `.github/` |
| P7 | Médio | Estrutura de navegação diverge das seis áreas da especificação. | `web/*.html` |
| P8 | Médio | Laboratório de análises, observatório ambiental e páginas municipais inexistentes. | — |
| P9 | Médio | A camada de pixels e a municipal estão no NOAA-20 por padrão; a documentação diz o contrário (K1). | docs |
| P10 | Baixo | Indicador `pop_lit` saturado (0,96–1,00). | `web/data/indicators.json` |
| P11 | Baixo | Bundle do Turf (≈ 530 KB) carregado em todas as visitas ao mapa. | `web/vendor/openlux-draw/` |

## 6. Classificação de arquivos

| Categoria | Arquivos | Tratamento |
|---|---|---|
| Preservar sem alteração | `LICENSE`, `CITATION.cff`, `.zenodo.json`, `docs/references.json`, `data/metadata/downloads/*.json`, `docs/RELEASE_NOTES_v0.1.0.md`, `docs/PHASE*_*.md` | histórico e proveniência |
| Preservar com atualização | `README.md`, `CHANGELOG.md`, `docs/DECISIONS.md`, `docs/AUDITORIA_2_0.md`, `METHODOLOGY.md`, `docs/DICIONARIO_DE_DADOS.md` | atualizar conforme K1–K5 e as fases seguintes |
| Mover para fora da pasta pública | `web/data/downloads/revisao_noaa20/` | P1 |
| Dados publicados (aprovados) | `web/data/indicators.json`, `web/data/indicators_noaa20.json`, `web/data/municipios.geojson`, `web/data/pixels/` | manter; validar cientificamente antes de tratar como definitivos (ver Fase C) |
| Dados internos (não publicados) | `data/raw/`, `outputs/` | manter fora do git |
| Scripts científicos | `scripts/*.py`, `src/openlux/*.py` | preservar; revisar na Fase C; nada descartado |
| Testes | `tests/*.py` | preservar; ampliar na Fase C e F |
| Configuração de publicação | `wrangler.jsonc`, `web/_headers` | preservar; documentar na Fase F |

Nenhum script ou dado foi descartado nesta fase.

## 7. Testes realizados

| Data | Comando | Resultado |
|---|---|---|
| 2026-11-25 | `OPENLUX_CHROMIUM=/opt/pw-browsers/chromium python3 -m pytest -q tests` (branch com o PR #26 mergeado) | 226 passam, 1 pulado (teste remoto, exige `OPENLUX_URL`) |
| 2026-11-26 | `OPENLUX_CHROMIUM=/opt/pw-browsers/chromium pytest -q tests` (revisão de pendências) | 448 passam, 2 pulados |
| 2026-11-26 | `OPENLUX_URL=https://openlux.labdados.org pytest tests/test_deploy_publicado.py` | 252 passam |
| 2026-11-26 | `python scripts/build_relatorio_qualidade.py` | 11/11 verificações passam |
| 2026-11-25 | Sonda de produção `curl https://openlux.labdados.org/...` | `/data/indicators_noaa20.json`: 404 (ver P2) |
| 2026-11-25 | Fase B: `pytest -q tests` após mover a pasta de revisão, atualizar pyproject e criar o lock | 227 passam, 1 pulado (o pulado é o teste remoto) |
| 2026-11-25 | Prévia Cloudflare do commit `19afcc7` | Build e deploy com sucesso; `/explorar` 200, `indicators_noaa20.json` 200, `pixels/noaa20/2025.bin` 200 |
| 2026-11-25 | Capturas do navegador (desktop, 2x) da prévia local | Sem erros de console nas três visões; ver a sessão de verificação visual |

## 8. Pendências que dependem do responsável

1. **Guia da NASA:** enviar o PDF `BlackMarbleUserGuide_Collection2.0.pdf` ou confirmar unidades, máscaras e camadas no navegador (P3).
2. **Atualizar DECISIONS §15:** autorizar o addendum que registra o NOAA-20 como mapa padrão (K1).
3. **Cloudflare:** confirmar se a produção de `main` foi implantada (P2). Se não, enviar o trecho do log.
4. **Reprocessamento:** autorizar P75/P90/P95 e área acima de limiares a partir de `data/raw/`, com revisão antes de publicar.
5. **PDF:** aceitar dependência para gerar PDF ou preferir impressão pelo navegador.
6. **Camadas ambientais:** informar quais fontes oficiais usar (IBGE, INEA, ICMBio, MapBiomas). INEA respondeu 503 e IBGE 403 nas tentativas anteriores; ICMBio tem licença CC BY-ND 3.0 que proíbe derivados.
7. **Base do 2.0:** o prompt manda reconstruir a interface, mas também manda preservar o que funciona. Você disse que o protótipo é melhor; ele não está no repositório. Definir se o protótipo vira referência ou se a interface atual é a base.
8. **Tag `v0.1.0`:** criada pela interface do GitHub (push recusado com 403 nesta sessão).
9. **Zenodo:** nova versão só depois da conclusão do 2.0, publicada por você.

## 9. Problemas conhecidos

- Não há resultado validado cientificamente. Todos os indicadores são **não validados**, como declarado no README.
- O S-NPP tem ruído de fundo maior a partir de 2022; a causa não foi identificada (METHODOLOGY §13).
- O sinal da tendência depende da janela de anos.
- Não há comparação com valores publicados.
- A validação em campo com SQM não foi feita (`docs/FIELD_VALIDATION.md`).

## 10. Próximas ações

Fase A: concluída e mergeada (PR #27). Fase B: concluída, com a exceção do build de produção (P2), bloqueado pelo responsável.

1. Fase C: bloqueada no guia oficial da NASA (pendência 1) e na fonte INEA (nova tentativa agendada para 2026-11-26 01:58 UTC).
2. Enquanto isso, itens de Fase C que não dependem do guia: confirmar SIRGAS 2000 e medir a diferença para WGS84; revisar a agregação municipal; reproduzir o pipeline a partir de `data/raw/` e comparar com os hashes do Apêndice C de METHODOLOGY.

## 11. Revisão de pendências (2026-11-26)

Itens que estavam NÃO INICIADOS e não dependem de terceiros, executados nesta revisão:

| Item | Estado | Evidência |
|---|---|---|
| Deploy (P2) | CONCLUÍDO | Conteúdo publicado confere com o repositório (252 testes) |
| Valores acima de 6553,5 | CONCLUÍDO | float32 em ambos os sensores, sem truncamento |
| SIRGAS 2000 vs WGS84 | CONCLUÍDO PARCIAL | Operação EPSG única, noop, acurácia 1,0 m; sem grade medida |
| Revisão da agregação municipal | CONCLUÍDO | Leitura de `zonal.py`; testes passam |
| Relatórios de qualidade | CONCLUÍDO | `web/qualidade.html` regenerado, 11/11 |
| Reprodutibilidade completa | PARCIAL | Só NOAA-20 verificado; S-NPP e Apêndice C pendentes |

Itens que continuam pendentes e dependem de você ou de terceiros:

1. Guia oficial da NASA (unidades, máscaras, camadas): BLOQUEADO.
2. Alerta 171686 e degradação do DNB do S-NPP: BLOQUEADO / VALIDAR CIENTIFICAMENTE.
3. Grade oficial SIRGAS 2000 → WGS84 para medir a diferença: sem fonte verificada.
4. Proteção da branch principal: exige administrador.
5. Tag `v0.1.0`: push recusado com 403.
6. Fase 7: **conflitos de decisão** entre este plano e o histórico da conversa. (a) Áreas urbanizadas do IBGE: plano diz BLOQUEADO por licença não verificada; o histórico registra publicação como derivados com base na IN 47/2025. (b) MapBiomas: plano registra autorização do Brasil (CC BY 4.0); o histórico registra recomendação de exclusão. (c) UCs do CNUC: plano diz não publicadas; o histórico registra publicação. Precisa de decisão sua antes de qualquer alteração pública.
7. INEA: data da nova tentativa registrada de forma divergente (2026-11-26 01:58 UTC aqui; 2026-11-27 02:00 UTC no histórico). Confirmar.
8. Camadas GIS para download além dos limites municipais: NÃO INICIADO.
9. Zenodo e nova versão (Fase 13): só após conclusão do 2.0, com publicação manual.

### Registro de 2026-11-26: guia oficial

O responsável enviou o *Black Marble User Guide (Collection 2.0)*, datado de out/2024. Confirmado: unidades, nomes de camadas, fill values, códigos de qualidade (Tabela 12) e códigos de Land_Water_Mask (via Tabela 6). Não confirmado pelo guia: degradação do DNB do S-NPP e alerta 171686 (ambos de 2025, posteriores ao guia). Esses dois itens continuam abertos.

## 12. Encerramento da distribuição do S-NPP (verificado em 2026-11-26)

Fontes lidas por um subagente de leitura web (texto relatado, não conferido linha a linha pelo responsável):

| Fonte | Conteúdo | Situação |
|---|---|---|
| LAADS, alerta 199913 | "Cessation of S-NPP data to users on November 02, 2026"; cessação às 13:00 UTC de 2026-11-02 (dia 306); campo *Start Date* da página diz 2026-11-01 13:00 (divergência não explicada); arquivo histórico **continua disponível**; migração para NOAA-20 e NOAA-21; mapeia VNP46A4 → VJ146A4 (NOAA-20) e VJ246A4 (NOAA-21) | Lido |
| NOAA NESDIS (publicado 2026-08-03) | Fim da entrega de produtos científicos do S-NPP às 13:00 UTC de 2026-11-02; "Permanent"; a página **não** diz se o arquivo histórico permanece | Lido |
| NOAA, atualização #3 (2026-10-30 14:00 UTC) | "delivery ... will cease on November 02, 2026 15:40 UTC". Horário revisado de 13:00 para **15:40 UTC** | Lido (links reais da página de aviso, não os de tentativa) |
| NOAA, atualização #4 (2026-11-02 18:00 UTC) | Cessação "took effect today at 15:40 UTC"; desligamento do HRD no mesmo horário; descida orbital a partir de 1º/12/2026 até reentrada prevista por volta de 12/12/2026 | Lido. Não menciona arquivo histórico |
| Earthdata (alerta de 1º/11/2026) | HTTP 403 | Não lido |

Consequências para o projeto:
1. A série S-NPP de 2012 a 2025 usada no site permanece reproduzível a partir de `data/raw/` (cópia local) com os hashes registrados. A nova distribuição não altera o que já foi processado.
2. O site ainda não diz que a distribuição do S-NPP foi encerrada. Isso deve entrar após confirmação da data e do horário nas atualizações da NOAA.
3. NOAA-21 (VJ246A4) não está nos dados locais e não foi avaliado. Usá-lo exige análise de comparabilidade, incluindo o viés de 2021 entre S-NPP e NOAA-20 registrado no LAADS. Decisão de escopo pendente do responsável.
4. Alertas de NOAA-20 (VJ146) **não verificados** nesta revisão.

Pendências deste item: (horário confirmado em 15:40 UTC pelas atualizações #3 e #4; o aviso original de 13:00 UTC foi superado); ler o alerta 199913 diretamente; verificar alertas do NOAA-20; decidir sobre o NOAA-21.

## 13. Alertas LAADS do NOAA-20 (VJ146), verificados em 2026-11-26

Lista de alertas do LAADS (397 entradas) lida sem filtro, porque a busca por JavaScript não rodou na leitura automatizada. Páginas individuais lidas (texto relatado por subagente de leitura web; não conferido linha a linha pelo responsável):

| Alerta | Tema | Efeito declarado sobre VJ146A4 / dados locais |
|---|---|---|
| 199977 (2024-04-11) | Manobra de rephasing do NOAA-20, 20/03 a 06/04/2024 | Dados L1 do período ficam em arquivo de teste não público; processamento de produtos de terra suspenso no período; NRT interrompido de 20/03 a 04/04; reprocessamento a partir de 25/03/2024 com aviso de que os dados podem ainda ser afetados. **Afeta o ano de 2024 da série NOAA-20; efeito não quantificado** |
| 199940 (2025-04-29) | Soft release da v2.0 das composições lunares BRDF anuais e mensais (SNPP e NOAA-20) | Inclui VJ146A3 e VJ146A4 como soft release: download só por URL direta, sem busca no LAADS nem no Earthdata. A página diz "Yearly" no título, mas descreve VJ146A4 como "Daily Moonlight-adjusted". **Inconsistência na própria página; confirmar o identificador antes de citar** |
| 199948 (2025-01-09) | Soft release de produtos de luz noturna (SNPP e NOAA-20) | VJ146A1 e VJ146A2 em soft release. Confirma a mudança do DNB para ponto flutuante na v2.0 (já usada no plano). Diz que o DNB do SNPP degradou e que NOAA-20 e NOAA-21 são estáveis |
| 199944 (2025-02-27) | Produtos de terra v2.0 (ponteiro para o LP DAAC) | Não cita VJ146 |
| 200110 (2020-11-09) | Exclusão acidental de L1 C2 do JPSS-1 no arquivo 5200 | Dados recuperados ou reprocessados segundo a página. Não cita VJ146 |

Consequências:
1. **Ano de 2024 (NOAA-20):** o período do rephasing (20/03 a 06/04/2024) precisa de avaliação científica antes de a série anual ser tratada como definitiva. Sugestão: comparar a contagem de observações válidas e a radiância por município nesse período com os meses vizinhos. **Não publicar conclusão sem essa análise.**
2. **Soft release:** o VJ146A4 e os demais produtos v2.0 usados não aparecem na busca do LAADS. Isso afeta a citação e a verificação de proveniência. Os hashes locais e os metadados de download continuam sendo a prova de origem.
3. **Discrepância do identificador:** antes de citar o VJ146A4 como "anual", confirmar com o LP DAAC ou com a documentação do produto.

**Não consegui confirmar:** as atualizações #3 e #4 da NOAA (HTTP 404 e 403) e a página da Earthdata (HTTP 403). O horário de cessação do S-NPP continua não confirmado.

## 14. Estado consolidado (2026-11-27)

Esta seção resume o que está em `main` e o que depende de terceiros ou do responsável. As seções anteriores permanecem como registro histórico.

### Concluído e publicado

| Item | PR | Evidência |
|---|---|---|
| Página inicial didática sobre poluição luminosa | #46 | `web/index.html`, `web/css/inicio.css`, `web/js/inicio.js` |
| Mapa interativo nas 92 páginas municipais | #46 | `scripts/build_web_municipios.py`, `web/js/municipio-mapa.js` |
| Mapa de áreas urbanizadas (IBGE 2019) interativo | #47 | `web/js/ambiental.js` |
| Mapa de diferenças do laboratório interativo | #48 | `web/js/laboratorio.js` |
| Mapa de localização em metodologia e dados abertos | #49 | `web/js/mapa-estado.js` |
| Textos didáticos (explorador, laboratório, dados, metodologia, qualidade, ambiental) | #50 | HTML das páginas |
| Unidades de conservação do RJ (CNUC 2025-08), com nomes | #51, #54 | `web/data/downloads/openlux_ucs_rj_cnuc_2025_08.geojson`; nomes conferidos no relatório oficial em 2026-11-27 para 4 UCs |
| Cobertura do solo do estado (MapBiomas Coleção 11, 1985–2025) | #52 | `web/data/downloads/openlux_cobertura_rj_mapbiomas_col11.csv` |
| Remoção de `prototipo.js` e `observatorio.js` | #53 | — |
| Mapa-base OpenStreetMap opcional no explorador | #45 | `web/js/explorador.js` |

### Pendente, com dependência externa ou do responsável

| Item | Estado | O que falta |
|---|---|---|
| Hidrografia (corpos d'água) | BLOQUEADO | Fonte com licença clara. A BHO da ANA tem reserva de direitos (© 2015 ANA); os metadados que trariam a licença retornaram 403 ao acesso automatizado. Decisão do responsável sobre OpenStreetMap (ODbL) |
| Áreas costeiras | NÃO INICIADO | Fonte verificada |
| Mapa municipal de cobertura do solo (MapBiomas) | BLOQUEADO | Download de GeoTIFF suspenso no site do MapBiomas; o acesso por Google Earth Engine exige conta |
| ICMBio | EXCLUÍDO | Licença CC BY-ND 3.0 proíbe derivados (DECISIONS §2) |
| INEA (unidades estaduais) | BLOQUEADO | Hosts sem conexão em 25/11, 26/11 e 27/11; nova tentativa agendada para 28/11/2026, 13:55 UTC |
| Validação em campo com SQM | NÃO REALIZADA | Protocolo em `docs/FIELD_VALIDATION.md`; nenhuma medição feita. Não declarar validação |
| Guia oficial NASA (Collection 2.0) | CONCLUÍDO PARCIAL | Unidades, camadas, fill values e códigos de qualidade confirmados (guia de out/2024). Alerta LAADS 171686 e nota sobre degradação do DNB do S-NPP não cobertos pelo guia |
| Alerta LAADS 199913 (encerramento do S-NPP) | CONCLUÍDO | Cessação às 15:40 UTC de 2026-11-02, confirmada nas atualizações #3 e #4 da NOAA; arquivo histórico disponível segundo o alerta |
| Proteção da branch `main` | BLOQUEADO | Exige permissão de administrador |
| Tag `v0.1.0` | BLOQUEADO | Push recusado com 403 nesta sessão |
| Fase 13 (Zenodo, nova versão) | NÃO INICIADO | Só após conclusão do 2.0; publicação manual pelo responsável |

### Decisões que dependem do responsável

1. Hidrografia: fonte com licença clara, ou OpenStreetMap com licença ODbL para os derivados.
2. Validação em campo: quem executa as medições e quando.
3. Zenodo: quando publicar a versão 2.0, e com que metadados.
4. NOAA-21 (VJ246A4): incluir neste 2.0 ou deixar como proposta futura.

### Atualização de 2026-11-28

- **INEA:** a nova tentativa agendada para 28/11/2026, 13:55 UTC, falhou. Os hosts `www.inea.rj.gov.br`, `geoportal.inea.rj.gov.br` e `dadosabertos.inea.rj.gov.br` continuam sem conexão (HTTP 000). Não reagendado automaticamente; decisão do responsável.
- **README:** atualizado com a página inicial atual, os mapas interativos e o estado das camadas. Capturas 15 a 17 feitas em 2026-11-28 a partir da versão atual.
- **Hidrografia:** continua bloqueada. Os metadados da BHO da ANA retornam 403 ao acesso automatizado; a licença não foi verificada.
- **MapBiomas em mapa:** continua bloqueado. O download de GeoTIFF segue suspenso no site do MapBiomas.

## 15. Diagnóstico da Fase 1 do prompt de remodelação (2026-11-30)

Escopo: verificação dos pontos apontados no prompt de remodelação, com evidência no repositório. A remodelação visual **não** foi iniciada. Uma referência visual comercial (print de uma ferramenta de análise de localização) foi recebida; não será copiada, conforme a diretriz do prompt contra interfaces que imitem produtos comerciais.

| Ponto | Situação verificada | Estado |
|---|---|---|
| 4.1 Sensores | Interface e catálogo tratam NOAA-20 como primário e S-NPP como continuidade. Falta um quadro único por indicador, mapa e arquivo indicando o sensor usado | EM ANDAMENTO |
| 4.2 Rephasing NOAA-20 (2024) | Alerta LAADS 199977 (manobra 20/03 a 06/04/2024): dados L1 do período em arquivo de teste; reprocessamento com aviso de possível efeito. Nenhuma análise de comparabilidade feita ainda | NÃO INICIADO |
| 4.3 Metadados e citações | `web/data/downloads/metadata.json` é legado: título "S-NPP, RJ", cobertura 2012–2025, commit `2889bb9`. `web/dados.html` e `CITATION.cff` citam só VNP46A4; não há nenhuma citação de VJ146A4 (0 ocorrências) embora o NOAA-20 seja o sensor primário | BLOQUEADO para correção final (exige decisão sobre a versão citada e o DOI); correção documental pode ser feita antes |
| 4.4 Diretórios públicos | Nenhum arquivo de revisão em `web/` (verificado por `git ls-files`). Pasta de revisão fora de `web/` | CONCLUÍDO (verificado) |
| 4.5 Observatório ambiental | Texto do INEA dizia "nova tentativa agendada", mas a última tentativa (28/11) falhou e não há novo agendamento | CONCLUÍDO nesta fase (texto corrigido) |
| 4.5 Unidades de conservação | Nomes conferidos no relatório oficial do CNUC para quatro UCs; documentação em `docs/LICENSING.md` seção 8 | CONCLUÍDO |
| Referência visual comercial | Print recebido; não será imitado | REGISTRADO |

### Fase 2 (próxima): pendências priorizadas

1. Rephasing NOAA-20 de 2024: comparar contagens de observações válidas e radiância municipal em março–abril de 2024 com os meses vizinhos; decidir sobre ressalva nos gráficos. Não publicar conclusão sem essa análise.
2. Metadados: atualizar `metadata.json` para descrever o conjunto efetivamente publicado (ou marcá-lo como legado), sem alterar DOI nem versão publicada.
3. Citação: incluir referência ao VJ146A4 (NOAA-20) em `dados.html` e `CITATION.cff`, com DOI verificado na fonte, sem alterar DOIs existentes. Depende de confirmação do DOI do produto NOAA-20.
4. Harmonização de sensores: documentar por indicador qual sensor é usado, com referência a DECISIONS §15.

## 16. Fase 2 do plano de remodelação (2026-11-30)

| Item | Estado | Evidência |
|---|---|---|
| Rephasing NOAA-20 (março–abril de 2024) | BLOQUEADO | Os compostos mensais locais (VJ146A3) cobrem só 2021–2023. Os de 2024 estão no LAADS, mas o download exige o token Earthdata do usuário, que não foi salvo nesta sessão. Sem os dados, não há análise. Não foi publicada nenhuma conclusão |
| Metadados (`metadata.json`) | CONCLUÍDO (verificado) | O arquivo descreve só os produtos S-NPP (título, cobertura 2012–2025 e commit `2889bb9` são coerentes com esse escopo). A inconsistência estava na citação, não no arquivo. Não alterado |
| Citação do NOAA-20 | CONCLUÍDO | DOI `10.5067/VIIRS/VJ146A4.002`, obtido nos metadados do próprio arquivo VJ146A4 local (`identifier_product_doi`). Incluído em `web/dados.html` (bloco separado; o bloco do S-NPP permanece) e em `CITATION.cff` (references) |
| Harmonização de sensores (documentação por indicador) | NÃO INICIADO | Próximo item, depende de revisão do quadro de indicadores |

Os DOIs existentes (versão 0.1.0 e concept) não foram alterados.

## 17. Harmonização de sensores: qual sensor alimenta cada elemento (2026-11-30)

Levantamento feito no código e nas páginas publicadas. Não há harmonização estatística entre S-NPP e NOAA-20: as duas séries são exibidas lado a lado, e a comparabilidade não foi demonstrada (ver seção 16 sobre o rephasing de 2024 e a seção 13 de METHODOLOGY.md sobre o ruído do S-NPP a partir de 2022).

| Elemento | Sensor padrão | Outro sensor disponível | Fonte no código | Observação |
|---|---|---|---|---|
| Página inicial (distribuição por classe e média estadual) | NOAA-20 | — | `web/js/inicio.js` lê `indicators_noaa20.json` | Só NOAA-20 |
| Explorador: mapa municipal por ano | NOAA-20 | S-NPP com `?s=snpp` | `web/js/explorador.js` (`sk = noaa20` por padrão) | Trocar o sensor recarrega a página |
| Explorador: mapa de pixels | NOAA-20 | S-NPP | `web/data/pixels/noaa20/`, `pixels/snpp/` | Aviso de ruído do S-NPP a partir de 2022 |
| Explorador: percentis dos pixels | NOAA-20 | S-NPP | `openlux_percentis_pixels_{noaa20,snpp}.csv` | Por sensor |
| Laboratório: indicadores e comparações | NOAA-20 | S-NPP com `?s=snpp` | `web/js/laboratorio.js` (`sensor = noaa20`) | Tendência por pixel e contagem de pixels só para NOAA-20 |
| Laboratório: mapa de diferenças 2018→2025 | NOAA-20 | — | `indicators_noaa20.json` (`trends`) | Só NOAA-20 |
| Páginas municipais: indicadores e PDF | NOAA-20 | — | `scripts/build_web_municipios.py` | Ano mais recente e distribuição de pixels do NOAA-20 |
| Páginas municipais: série histórica | NOAA-20 (sólido, 2018–2025) | S-NPP (tracejado, 2012–2025) | `build_web_municipios.py`, legenda da série | Exibidas juntas, sem harmonização; aviso de ruído do S-NPP |
| Observatório ambiental: áreas urbanizadas e fração urbana | IBGE 2019 (não é sensor) | — | `web/js/ambiental.js` | Sem dado de sensor |
| Observatório ambiental: análise UC × radiância | NOAA-20, 2025 | — | `docs/ANALISE_AMBIENTAL_EXPLORATORIA.md` | Resultados exploratórios, não publicados como indicador oficial |
| Metodologia e dados: mapa de localização | NOAA-20 | — | `web/js/mapa-estado.js` | Só NOAA-20 |
| Cobertura do solo (MapBiomas) | não aplicável | — | `openlux_cobertura_rj_mapbiomas_col11.csv` | Não é sensor de radiância |

### Pontos abertos da harmonização

1. Não há teste estatístico de comparabilidade entre sensores no período 2018–2025. O arquivo `sensor_comparison` descreve diferenças, mas não é uma harmonização.
2. A série S-NPP de 2012–2025 e a série NOAA-20 de 2018–2025 se sobrepõem em 2018–2025. Essa sobreposição é o material natural para uma comparação formal, a ser feita antes de qualquer afirmação sobre continuidade.
3. Enquanto o rephasing de 2024 não for analisado (seção 16), não se deve afirmar comparabilidade temporal do NOAA-20 em 2024.
4. A página inicial e o laboratório não misturam sensores. As páginas municipais misturam apenas na mesma figura, com aviso.

## 18. Verificação pós-publicação (2026-11-30, commit `ba092b0`)

Verificação do site público `https://openlux.labdados.org` contra `main`:

| Verificação | Resultado |
|---|---|
| Arquivos publicados iguais aos do repositório (`tests/test_deploy_publicado.py`) | 256 passam, 0 falhas |
| Página inicial: classes por ano | 6 classes carregadas |
| Explorador: mapa municipal | 92 polígonos |
| Laboratório: mapa de diferenças | 92 polígonos |
| Observatório ambiental: áreas urbanizadas e UCs | 600 polígonos (92 municípios + 508 UCs) |
| Dados abertos: mapa de localização | 92 polígonos |
| Metodologia: mapa de localização | 92 polígonos |
| Página municipal (Niterói): mapa interativo | 92 polígonos |
| Qualidade | página carrega |
| Erros de JavaScript no console (excluindo avisos de CSP da injeção do Cloudflare) | nenhum |

Limite da verificação: foi feita com Chromium headless, em desktop. A verificação em celular do site publicado não foi repetida nesta etapa; a largura do documento em 390 px foi medida na branch antes da publicação.

## 19. Revisão de layout (Fase 3, 2026-11-30)

Paleta mantida (decisão do responsável). Contraste verificado: texto claro, suave e de destaque sobre o fundo noturno passam no WCAG AA (mínimo de 4,5:1); os cartões de vidro não foram medidos.

Auditoria em 390 px e 1280 px, nas 8 páginas publicadas: nenhuma com rolagem horizontal da página e nenhum erro de JavaScript no navegador.

Correções:
- **Página inicial (desktop):** a legenda de classes sobrepunha rótulos e o último rótulo de cada linha passava da borda. Os rótulos agora quebram dentro do item.
- **Explorador (celular):** o menu horizontal continua rolável, mas a barra de rolagem estava oculta e "Dados abertos" ficava cortado sem indicação. A barra agora aparece.

Não alterado: cores, tipografia, estrutura das páginas e textos.

## 20. Fases 2 e 3 do prompt mestre (2026-12-01)

- **Fase 2, rephasing NOAA-20 (2024):** continua BLOQUEADA. O acesso ao arquivo do LAADS retorna redirecionamento para a página de licenças. A credencial salva no ambiente não é aplicada nesta sessão. Nenhuma análise foi feita nem publicada.
- **Fase 3, explorador (opção a):** o tooltip do município passou a mostrar a unidade (nW·cm⁻²·sr⁻¹), como a legenda. Os demais textos didáticos ("Como ler o mapa") já existiam.
- Testes do explorador, interação e consistência: 31 passam.

## 21. Imagem de abertura derivada do Black Marble (2026-12-01)

- Decisão do responsável: publicar a imagem como derivada, com citação do DOI `10.5067/VIIRS/VJ146A4.002`.
- Gerada por `scripts/build_imagem_rio.py` a partir do composto anual VJ146A4 de 2025 (tile h13v11), recortada no estado do Rio de Janeiro e colorida com a paleta do site. Arquivo: `web/img/rio_noturno_2025.jpg`.
- O raster bruto segue não publicado (`data/raw/`, fora do versionamento).
- Registro da licença em `docs/LICENSING.md`.
- Testes: 444 passam, 1 pulado. Página inicial sem erro em 390 px e 1280 px.

## 22. Refino da página inicial (2026-12-01)

- A imagem de abertura agora é recortada pelo contorno dos 92 municípios (antes era a caixa de busca, que incluía trechos de MG, ES e mar). A legenda corrigida diz "recortada pelo contorno dos 92 municípios".
- Escala de 100 km, orientação norte e rótulos de seis cidades, com fonte maior para o tamanho de exibição.
- Destaque acima da dobra com a média estadual publicada: 3,33 em 2018 e 3,93 em 2025 (+18%), lidos de `web/data/indicators_noaa20.json`. O texto reforça que é estimativa orbital.
- Texto e imagem lado a lado a partir de 900 px; empilhados no celular.
- Testes: 444 passam, 1 pulado. Sem erro de JavaScript e sem rolagem horizontal em 390 px e 1280 px.

## 23. Fase 5: harmonização dos metadados dos dados abertos (2026-12-02)

Auditoria do catálogo (`web/data/downloads/catalogo.json`): 20 entradas, com SHA-256 e tamanhos conferidos, sem arquivo órfão, com licença, fonte e situação em todas. Licenças conferidas com `docs/LICENSING.md`.

Lacuna encontrada: `metadata.json` descreve só o S-NPP e lista 2 dos 20 arquivos. Os 2 CSVs do NOAA-20 não tinham nenhum registro de citação, DOI do produto nem ressalvas próprias.

Correção:
- Novo `web/data/downloads/metadata_noaa20.json`, gerado por `scripts/build_web_downloads.py` (função `build_noaa20`). Traz o DOI do VJ146A4, a citação do produto, a licença e as ressalvas do NOAA-20, incluindo a manobra de rephasing de 20/03 a 06/04/2024 (alerta LAADS 199977), que ainda não foi analisada.
- `metadata.json` do S-NPP não foi alterado: ele descreve a versão 0.1.0 publicada e seus DOIs.
- `scripts/build_catalogo.py` registra o novo arquivo. Os CSVs regenerados são idênticos aos publicados.
- Testes: 447 passam, 1 pulado. Cobrem SHA-256, DOI do produto, ressalva do rephasing e registro no catálogo.
