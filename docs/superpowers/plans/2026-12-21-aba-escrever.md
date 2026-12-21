# Aba "Escrever" Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Adicionar ao Kanji do Dia a Dia uma aba em que a Hiromi escreve o kanji com o dedo a partir de um desafio (português ou romaji com □), vê a resposta animada e pode refazer.

**Architecture:** Tudo continua em `index.html` (funções globais, estado `S`, `commit`) com um flag global `WRITE` que troca só a tela do card. Os traços vêm de `strokes.json`, gerado uma vez do KanjiVG por `tools/build_strokes.py` e carregado de forma preguiçosa. A animação é desenhada em tempo de execução a partir das linhas (SVG, `stroke-dashoffset`).

**Tech Stack:** HTML/JS puro (sem build), Python 3 para o gerador e os testes, Playwright (Chrome) para testar a página, KanjiVG (CC BY-SA 3.0).

**Spec:** `docs/superpowers/specs/2026-12-21-aba-escrever-design.md`

## Global Constraints

- Rodar offline, sem IA e sem rede no uso; `strokes.json` só é carregado ao abrir a aba "Escrever".
- Preservar o padrão do projeto: `index.html` único, funções globais, `S`/`save()`/`commit()`/`bump()` existentes; sem framework nem bundler. Não criar chaves novas no `localStorage` (o backup continua válido).
- Texto da interface em português do Brasil; a mascote Tori e o tom atuais valem para qualquer mensagem nova.
- Toda mudança atualiza o repositório (`MiojoFrio13/kanji-do-dia-a-dia`) e o card da Central de projetos juntos.
- Nada é apagado nos arquivos do Junji sem autorização dele. Arquivos temporários de `C:\Users\henry\kanji-job` não entram neste plano.
- Créditos do KanjiVG (© Ulrich Apel, CC BY-SA 3.0) no README e no rodapé do app.
- **Alvo: APK Android (Capacitor/WebView) em celular e tablet, toque primeiro.** Nada pode depender de mouse, hover ou teclado; `fetch('strokes.json')` com caminho relativo (funciona no WebView); alvos de toque de pelo menos 44 px; a área de desenho com `touch-action:none` e `overscroll-behavior:none` para a página não rolar nem puxar para atualizar; aceitar dedo e caneta (S Pen do Tab S6).
- Gastos novos (download grande, serviços pagos) só com autorização do Junji.

## Review Focus

1. Kanji sem entrada em `strokes.json`: a tela mostra o kanji parado com aviso e deixa marcar Acertei/Errei (não quebra).
2. `strokes.json` não carrega (offline na primeira vez, arquivo ausente no APK): mensagem "Não consegui carregar os traços" e a aba volta a funcionar ao tentar de novo.
3. Dois dedos ou palma na tela: só o primeiro ponteiro desenha (dedo ou caneta); a página não rola nem puxa para atualizar enquanto ela escreve.
4. Girar o tablet ou redimensionar no meio do desenho: os traços continuam no lugar (coordenadas normalizadas de 0 a 1). Celular pequeno em pé (360 px de largura): as duas caixas (desenho e resposta) continuam com pelo menos 150 px.
5. Voltar ao início durante o modo escrever: o flag `WRITE` é desligado e os cards normais voltam a abrir; backup e restauração seguem iguais.

---

## File Structure

- Create `tools/build_strokes.py`: lê `kanji.json` + uma pasta local do KanjiVG, escreve `strokes.json` e `strokes-report.txt`.
- Create `tools/test_build_strokes.py`: testes do gerador (unittest).
- Create `tools/test_escrita.py`: testes da página com Playwright (servidor estático local + Chrome).
- Create `strokes.json`: `{ "日": ["M..", ...], ... }`, uma lista de paths SVG (viewBox 109) por kanji.
- Modify `index.html`: lógica pura, tela de escrita, entradas nos menus, rodapé com crédito.
- Modify `apk/montar.bat`, `apk/LEIA-ME.md`, `README.md`.

---

### Task 1: Gerador de traços (`strokes.json`)

**Files:**
- Create: `tools/build_strokes.py`, `tools/test_build_strokes.py`, `strokes.json`, `strokes-report.txt`

**Interfaces:**
- Produces: `parse_strokes(svg_text: str) -> list[str]` (valores `d` dos paths cujo id é `kvg:<hex>-s<N>`, na ordem do arquivo); `build(kanji: list[dict], src_dir: str) -> tuple[dict[str, list[str]], dict]` onde o 2º valor é `{"faltando": [k], "divergentes": [(k, tr, n)]}`; CLI `python tools/build_strokes.py --src <pasta do KanjiVG com kanji/*.svg>`.

- [ ] **Step 1: Pedir acesso de escrita à pasta do repositório** (`device_request_folder_access`, sem `read_only`) e copiar para o repositório o spec e este plano em `docs/superpowers/specs/` e `docs/superpowers/plans/`.
- [ ] **Step 2: Escrever os testes em `tools/test_build_strokes.py`.** `test_parse_strokes_ordem`: um SVG mínimo com três `<path id="kvg:065e5-s1" d="M1,1"/>`, `-s2`, `-s3` (e um `<path>` sem id de traço que deve ser ignorado) devolve `["M1,1","M2,2","M3,3"]`. `test_build_marca_faltando_e_divergentes`: com `kanji=[{"k":"日","tr":4},{"k":"山","tr":3},{"k":"X","tr":1}]` e uma pasta temporária contendo o SVG de 日 com 4 traços e o de 山 com 2 traços, `build` devolve `strokes` só com 日 e 山, `faltando==["X"]`, `divergentes==[("山",3,2)]`. `test_nome_do_arquivo`: o arquivo de 日 é `kanji/065e5.svg` (hex minúsculo com 5 dígitos).
- [ ] **Step 3: Rodar** `python -m unittest tools/test_build_strokes.py -v`. Esperado: falha por `build_strokes` inexistente.
- [ ] **Step 4: Implementar `parse_strokes` e `build` em `tools/build_strokes.py`.** Use `xml.etree.ElementTree` com o namespace do SVG; o CLI grava `strokes.json` (`ensure_ascii=False`, sem espaços extras) e `strokes-report.txt` (contagens e as listas).
- [ ] **Step 5: Rodar os testes de novo.** Esperado: 3 passam.
- [ ] **Step 6: Gerar de verdade.** `git clone --depth 1 https://github.com/KanjiVG/kanjivg <pasta temporária fora do repositório>` e rodar o CLI com `--src` apontando para ela. Conferir o tamanho de `strokes.json`; se passar de 1,5 MB, arredondar as coordenadas dos paths a uma casa decimal no próprio script e gerar de novo.
- [ ] **Step 7: Ponto de parada com o Junji.** Mostrar a ele os números reais do relatório: quantos kanjis completos, quantos faltando, quantos divergentes (com exemplos). Seguir só depois de ele ver; o padrão é usar o tamanho da lista do KanjiVG na checagem.
- [ ] **Step 8: Commit** de `tools/`, `strokes.json` e `strokes-report.txt` ("gera strokes.json a partir do KanjiVG").

### Task 2: Lógica pura em `index.html` (romaji, desafio, checagem de traços)

**Files:**
- Modify: `index.html`
- Create: `tools/test_escrita.py`

**Interfaces:**
- Produces (globais, dentro do `<script>` existente): `romaji(kana: string) -> string`; `desafio(c: {k,pt,ex:[palavra,leitura,sentido]}, tipo: 0|1) -> {titulo: string, sub: string}` (tipo 0 = português, 1 = romaji com □); `checaTracos(feitos: number, certo: number) -> {ok: boolean, msg: string}`.

- [ ] **Step 1: Criar `tools/test_escrita.py`** com um fixture que sobe `python -m http.server` na pasta do repositório, abre `http://localhost:<porta>/index.html` no Playwright (Chrome) e espera `DATA.length>2000`.
- [ ] **Step 2: Escrever os testes via `page.evaluate`.** `test_romaji`: `romaji("にほん")=="nihon"`, `romaji("がっこう")=="gakkou"`, `romaji("すいじゅん")=="suijun"`, `romaji("にほんじん")=="nihonjin"`, `romaji("きょう")=="kyou"`. `test_desafio`: para 日 (`ex` = 日本/にほん/Japão), `desafio(c,0).titulo=="dia; sol"` e `desafio(c,1).titulo=="□本 (nihon)"`; para 人 (`日本人`), `desafio(c,1).titulo=="日本□ (nihonjin)"`. `test_checa`: `checaTracos(4,4).ok==true`; `checaTracos(5,4)` tem `ok==false` e `msg` contendo "5" e "4".
- [ ] **Step 3: Rodar** `python -m pytest tools/test_escrita.py -v`. Esperado: falha (funções inexistentes).
- [ ] **Step 4: Implementar as três funções** no `<script>`, perto das utilitárias (`day`, `$`). `romaji` usa uma tabela de hiragana (inclui voz, `っ` dobrando a consoante seguinte, `ゃゅょ` e `ー`); `desafio` troca só a 1ª ocorrência do kanji na palavra de exemplo por `□` (tipo 1) e põe o sentido em `sub`.
- [ ] **Step 5: Rodar os testes.** Esperado: passam.
- [ ] **Step 6: Commit** ("romaji, desafio e checagem de traços").

### Task 3: Tela de escrita, resposta animada e Refazer

**Files:**
- Modify: `index.html`
- Test: `tools/test_escrita.py`

**Interfaces:**
- Consumes: `desafio`, `checaTracos` (Task 2); `strokes.json` (Task 1); do app: `queue`, `cur`, `MODE`, `DECK`, `inDeck`, `S`, `save`, `commit(ok)`, `missed`, `noc`, `done`, `render`, `counters`, `home`, `goBack`, `toast`.
- Produces: `let WRITE=false`, `let STROKES=null`; `loadStrokes() -> Promise<object|null>` (cache em `STROKES`, `null` se falhar); `openWrite(theme: string|null) -> void` (liga `WRITE`, define `DECK`, chama `openDeck`); `renderWrite(m: HTMLElement) -> void`; `registraPrimeiroErro(c) -> void`; `proximoSemNota() -> void`.

- [ ] **Step 1: Escrever os testes de interface** (Playwright, viewport 390x780, `strokes.json` real). `test_fluxo_acerto`: abrir `openWrite('tempo')`, a tela tem `#wcv` (canvas) e o texto do desafio; desenhar 4 traços sobre o canvas com eventos de ponteiro de toque (`PointerEvent` com `pointerType:'touch'`, `pointerdown`/`pointermove`/`pointerup` via `dispatchEvent`; o contexto do Playwright usa `has_touch=True` e `is_mobile=True`, nunca `page.mouse`) e ver "Traços: 4"; clicar "Ver resposta" mostra `#wans path` com 4 caminhos e a mensagem com "✓"; clicar "Acertei" avança e `S['日'].box==1`. `test_refazer_conta_primeiro_erro`: no kanji atual, desenhar 1 traço, "Ver resposta", "Refazer": `S[k].err==1` e `S[k].due` é amanhã, a tela volta ao desafio do mesmo kanji com "tentativa 2" e o canvas vazio; "Ver resposta" de novo mostra os botões "Rever traços", "Refazer" e "Próximo" (sem Errei/Acertei); "Próximo" avança sem alterar `S[k].err`. `test_desfazer_e_limpar`: 3 traços, "Desfazer" deixa 2, "Limpar" deixa 0. `test_pointer_extra_ignorado`: um segundo ponteiro com `pointerId` diferente enquanto o primeiro desenha não adiciona traço (disparar `PointerEvent` via `dispatchEvent`). `test_alvos_de_toque_e_sem_scroll`: no viewport 360x740, cada botão da tela de escrita tem altura >= 44 px, as duas caixas têm largura >= 150 px depois de "Ver resposta", e o estilo calculado de `#wcv` tem `touch-action: none`. `test_tablet_paisagem`: no viewport 1280x800 a tela de escrita cabe sem rolagem vertical da página. `test_resize_mantem_traco`: desenhar 1 traço, mudar o viewport para 780x390 e confirmar que ainda há 1 traço no estado e que o canvas foi redesenhado. `test_sem_strokes`: com a requisição de `strokes.json` bloqueada (`page.route` abortando), "Ver resposta" mostra "Não consegui carregar os traços" e os botões Acertei/Errei continuam funcionando; para um kanji ausente do mapa, mostra o kanji parado com o aviso. `test_voltar_desliga_write`: depois de `openWrite`, chamar `home()` deixa `WRITE==false` e `openDeck(null)` mostra o card normal (`#drag`).
- [ ] **Step 2: Rodar.** Esperado: falham.
- [ ] **Step 3: Implementar `loadStrokes`** (`fetch('strokes.json')`, guarda em `STROKES`, `null` e `catch` silencioso em falha) e `openWrite`/`WRITE`; em `render()`, quando `WRITE` e o modo é de card (`dia`, `all`, `err`), chamar `renderWrite(m)` no ponto em que hoje monta o card (`cur=queue[0]`); `home()` e `goBack()` para a home zeram `WRITE`.
- [ ] **Step 4: Implementar `renderWrite`.** Estado local por kanji: `tent` (1, 2, ...), `traços` (listas de pontos normalizados 0–1) e `mostrou`. A tela segue o protótipo `kanji-escrita-prototipo.html` (card com desafio, canvas `#wcv` com guia em cruz e `touch-action:none`, caixa `#wans` com `<svg viewBox="0 0 109 109">`, contador de traços, botões). Desenho só com o primeiro ponteiro (`isPrimary`, `pointerType` toque ou caneta), curva suavizada, redesenho no `resize`. O tipo do desafio alterna: índice par = português, ímpar = romaji. Tamanho do traço e cores da animação como no protótipo.
- [ ] **Step 5: Resposta animada.** "Ver resposta" espera `loadStrokes()`, calcula o certo como `STROKES[k].length` (ou `cur.tr` se o kanji não estiver no mapa), mostra `checaTracos(feitos, certo)` e anima os traços em sequência (cada um com `stroke-dashoffset`, ~0,5 s e 0,6 s de intervalo, cor por traço). "Rever traços" repete a animação. Sem traços no mapa, mostra o kanji em texto grande no lugar do SVG.
- [ ] **Step 6: Botões e nota.** Na tentativa 1: Acertei → `commit(true)`, Errei → `commit(false)`, Refazer → `registraPrimeiroErro(cur)` e `tent++`. `registraPrimeiroErro` faz o registro de erro de `commit(false)` sem reentrar na fila: em `dia`, `missed.add`, `err+1`, `box=0`, `due=day(1)`, `noc++`; em `err`, `err+1` e `noc++`; em `all`, só `noc++`; e `save()`, `bump(false)`. Da tentativa 2 em diante, "Próximo" chama `proximoSemNota()`: tira o kanji da fila (`queue.shift()`), `done++`, `render()`.
- [ ] **Step 7: Rodar os testes.** Esperado: passam, sem erros no console da página.
- [ ] **Step 8: Commit** ("aba Escrever: desenho, resposta animada e refazer").

### Task 4: Entradas nos menus, rodapé e empacotamento

**Files:**
- Modify: `index.html`, `apk/montar.bat`, `apk/LEIA-ME.md`, `README.md`
- Test: `tools/test_escrita.py`

**Interfaces:**
- Consumes: `openWrite` (Task 3), `renderHome`, `renderTheme`.

- [ ] **Step 1: Escrever o teste.** `test_entradas`: na home existe um botão "Escrever" (`.top3`) que, ao clicar, deixa `WRITE==true` e mostra `#wcv`; no tema existe "Escrever este tema" que abre só kanjis do tema (`DECK` igual ao tema); o rodapé da home contém "KanjiVG".
- [ ] **Step 2: Rodar.** Esperado: falha.
- [ ] **Step 3: Implementar** o botão "Escrever" ao lado de "Misto do dia", "Erros" e "Tudo" na home (`openWrite(null)`), o botão "Escrever este tema" em `renderTheme` (`openWrite(DECK)`) e a linha de crédito no rodapé (`.foot`).
- [ ] **Step 4: Empacotamento e documentos.** Em `apk/montar.bat` adicionar `copy /Y ..\strokes.json www\strokes.json`; no `apk/LEIA-ME.md`, mencionar `strokes.json` junto de "as duas páginas"; no `README.md`, listar a aba "Escrever" (com Refazer), `strokes.json`, `tools/` e o crédito do KanjiVG.
- [ ] **Step 5: Rodar todos os testes** (`python -m unittest tools/test_build_strokes.py` e `python -m pytest tools/test_escrita.py`). Esperado: tudo passa.
- [ ] **Step 6: Commit** ("entradas da aba Escrever, créditos e empacotamento").

### Task 5: Publicar e atualizar a Central

**Files:**
- Modify: card do projeto na Central de projetos (aba Estudos); artifact `https://claude.ai/artifact/Qy7TF7j2fMpga4t6tejjEX` se ele embute o app

**Interfaces:**
- Consumes: skill `anthropic-skills:publicar-projeto`.

- [ ] **Step 1: Carregar o skill `anthropic-skills:publicar-projeto`** e seguir os passos dele para enviar o repositório (push na `main`) e atualizar o card (resumo com "aba Escrever") e o artifact, os dois juntos.
- [ ] **Step 2: Verificar o site.** Abrir `https://miojofrio13.github.io/kanji-do-dia-a-dia/` (após o Pages publicar), abrir "Escrever", desenhar, ver a resposta animada e conferir que `strokes.json` responde 200.
- [ ] **Step 3: Avisar o Junji** do que testar no celular real (desenho, rotação, Refazer, botão "Voltar") e que o APK precisa de `montar.bat` e novo build para incluir a aba; não gerar o APK sem ele pedir.
