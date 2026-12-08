# CLAUDE.md — regras de trabalho no OpenLux

Estas regras valem para qualquer sessão de IA neste repositório. Elas vêm do código e dos documentos em `docs/`. Quando uma regra aqui conflitar com um pedido pontual, pergunte antes de agir.

## 1. O que é o projeto

Observatório de luminosidade noturna do Estado do Rio de Janeiro. Estima a radiância por município e por pixel a partir do VIIRS (NASA Black Marble): VNP46A4 (S-NPP, continuidade) e VJ146A4 (NOAA-20, sensor primário da interface). O resultado é uma **estimativa de radiância por sensoriamento remoto**, não brilho do céu, não exposição individual e não efeito sobre saúde.

- Plano mestre e estado atual: `docs/OPENLUX_2_0_MASTER_PLAN.md`
- Decisões: `docs/DECISIONS.md`
- Licenças e citações: `docs/LICENSING.md`
- Publicação e domínio: `docs/DEPLOYMENT.md`

## 2. Estrutura

| Caminho | Conteúdo |
|---|---|
| `web/` | Site estático publicado. É a única pasta servida (`wrangler.jsonc`, `assets.directory`). |
| `web/css/` | Quatro arquivos por escopo: `prototipo.css` (tokens), `paginas.css`, `explorador.css`, `inicio.css`. |
| `web/js/` | Um script por página ou função. `comum.js` é o utilitário compartilhado. |
| `web/data/` | JSON e CSV publicados. Gerados por scripts; não editar à mão. |
| `web/municipio/` | 92 páginas e PDFs gerados por `scripts/build_web_municipios.py`. |
| `web/vendor/` | Leaflet 1.9.4 e Turf (copiados). Não atualizar sem registrar a versão. |
| `src/openlux/` | Pipeline Python (leitura Black Marble, zonal, tendência, QA). |
| `scripts/` | Geradores de páginas, dados, catálogo e imagens. |
| `tests/` | pytest e Playwright. |
| `data/raw/` | Dados brutos. **Não versionados e não publicados.** |

## 3. Regras do site (CSP e cabeçalhos)

`web/_headers` define a Content-Security-Policy. Violar a política quebra o site em produção.

- **Sem script inline.** `script-src 'self'`. Todo JS vai em arquivo externo em `web/js/`.
- **Sem fonte externa.** `font-src 'self'`. Fontes novas precisam ser hospedadas no próprio site.
- **Imagens só de `'self'` ou `data:`.** A única exceção é `https://tile.openstreetmap.org`, carregado apenas quando o visitante liga o mapa-base (desligado por padrão).
- **Sem `connect-src` externo.** O site lê apenas `web/data/`.
- Estilos inline em atributos são aceitos (`style-src 'unsafe-inline'`), mas evite novos.
- Cache: `/data/*` com 5 minutos; `/vendor/*` com 1 dia.

## 4. Tokens e estilo

- Os tokens de cor estão **só** em `:root` de `web/css/prototipo.css`: `--noite`, `--azul`, `--luz`, `--luz2`, `--texto`, `--suave`, `--vidro`. Use `var(--…)` em vez de hexadecimal.
- Não há tokens de espaçamento, raio ou tipografia. Se precisar de um, crie no mesmo `:root` com nome descritivo e registre em uma seção datada de `docs/OPENLUX_2_0_MASTER_PLAN.md`.
- Escalas de dados (classes de luz) são arrays em JS. Mudar as cores exige atualizar **todas** as páginas que usam a escala, e os testes de contraste.
- Contraste: texto sobre o fundo noturno precisa passar WCAG AA (4,5:1). A medição atual está no plano mestre, seção 19.
- Escopo de CSS: prefixe por contexto (`.inicio`, `.explorador`, `.pagina`). Não crie seletores globais novos sem necessidade.
- **Ordem de carregamento importa.** `leaflet.css` carregado depois de `paginas.css` sobrescreve o fundo do mapa. Para mapas, use seletor mais específico (ex.: `.mapa-urb.leaflet-container`).
- Breakpoints em uso: `max-width: 640px`, `760px` e `min-width: 900px`. Verifique sempre em 390 px e 1280 px. Não deve haver rolagem horizontal da página.

## 5. Linguagem e conteúdo científico

- Todo texto público é em português do Brasil.
- Diga sempre **"estimativa de radiância por sensoriamento remoto"**. Nunca diga que mede brilho do céu, exposição de pessoas, saúde ou efeito sobre fauna e flora sem estudo que sustente.
- Não use superlativos sem base. Um teste de consistência de documentação já verifica isso.
- Não invente dados, DOIs, ORCIDs, referências ou resultados. Se não houver fonte verificada, diga que não há.
- Preserve sempre: DOI da versão `10.5281/zenodo.24510755`, DOI conceito `10.5281/zenodo.24510754`, ORCID `0009-0009-7250-6151`.
- DOIs de produtos NASA: VNP46A4 `10.5067/VIIRS/VNP46A4.002`; VJ146A4 `10.5067/VIIRS/VJ146A4.002`. Sempre cite o produto usado.
- Não altere a versão publicada nem o `metadata.json` do S-NPP, que descreve a versão 0.1.0.

## 6. Dados e licenças

- **Verifique a licença na fonte antes de usar qualquer material de terceiros.** Registre o resultado em `docs/LICENSING.md` com data e quem decidiu.
- Imagens e capturas de terceiros, inclusive de sites de divulgação, não entram no repositório sem essa verificação.
- Dados NASA: a política registrada é CC0 com pedido de citação. Derivados são publicados com citação do DOI do produto.
- Derivados municipais do site: CC BY 4.0, com atribuição ao IBGE quando aplicável.
- Raster bruto não é publicado. Só agregados e imagens derivadas.
- Ao gerar `web/data/`, rode o script correspondente e confirme o catálogo: `scripts/build_catalogo.py` atualiza `web/data/downloads/catalogo.json` com SHA-256 e tamanho.
- Nunca inclua dados do Atlas de Falchi et al. (CC BY-NC) no repositório ou no Zenodo.

## 7. Não copie interfaces comerciais

O projeto não imita produtos comerciais de análise de localização ou de mapas. Isso vale para layout, cores, painéis e disposição de controles. Uma referência visual pode orientar ideias gerais (como painel de camadas com alternâncias), mas o resultado precisa ter identidade própria. Se o pedido for copiar a aparência de um produto específico, recuse e explique o motivo.

## 8. Figma e design

- Não há sistema de design formal nem Storybook.
- Antes de implementar um design do Figma, confirme as restrições das seções 3, 4 e 5.
- Fontes e imagens do design precisam ser exportadas e hospedadas em `web/`, nunca referenciadas por URL externa.

## 9. Testes e verificação

- Suíte completa: `python3 -m pytest -q tests`. Com navegador: `OPENLUX_CHROMIUM=/opt/pw-browsers/chromium`.
- Site publicado: `OPENLUX_URL=https://openlux.labdados.org python3 -m pytest -q tests/test_deploy_publicado.py` compara o SHA-256 de cada arquivo com o repositório.
- Para mudança visual, verifique com captura real em 390 px e 1280 px. Confira erro de JavaScript no console e largura do documento.
- Não pule nem desative teste para ficar verde. Se um teste falhar, encontre a causa.

## 10. Git e pull requests

- **Nunca faça push direto em `main`.** Crie uma branch `claude/<assunto>`.
- Abra PR **em rascunho**. Use o template do repositório, se houver, e não inclua credenciais, nomes de ambiente ou detalhes internos.
- **Merge só com pedido explícito** (por exemplo "mergeia o PR N") e **CI verde no head atual**. Use `expectedHeadSha` com o SHA completo de 40 caracteres.
- Não force-push nem reescreva histórico de branch alheia. Se houver conflito com `main`, faça merge da base na branch.
- Commits: mensagem em português, com os trailers de atribuição da sessão.
- Não inclua identificadores de modelo em commits, títulos de PR, corpos de PR, comentários de código ou artefatos publicados.

## 11. Ao terminar uma tarefa

1. Rode a suíte relevante e registre o resultado no PR.
2. Atualize `docs/OPENLUX_2_0_MASTER_PLAN.md` com uma seção datada, se a mudança alterar o estado do projeto.
3. Diga o que ficou bloqueado e por quê. Não substitua dado ausente por valor inventado.
