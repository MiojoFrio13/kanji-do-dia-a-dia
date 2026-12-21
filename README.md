# Kanji do Dia a Dia

Flashcards dos **2.136 kanjis de uso comum (jōyō)** para quem já sabe um pouco de japonês e esquece os kanjis do dia a dia. Feito para estudar uns 10 minutos por dia, no celular ou no tablet.

**Abrir:** https://miojofrio13.github.io/kanji-do-dia-a-dia/

## O que tem
- **Cards que viram:** de um lado o kanji, do outro o significado em português, as leituras ON e KUN e uma palavra de exemplo. Arrastar para a direita é "Já sei", para a esquerda é "Revisar".
- **32 baralhos por tema**, em cinco seções (Para começar, Pessoas e sociedade, O mundo em volta, Ações, Por dentro), cada um dividido em partes de 25 kanjis, mais um misto do dia, um baralho de erros e a revisão de tudo.
- **Revisão espaçada:** o que ela acerta volta em 1, 2, 4, 8, 16 e 32 dias; o que erra volta amanhã.
- **Tori, o passarinho:** mascote que comemora, cobra e faz piada. Tem sequência de dias com chama, meta diária de 20 cards e pontos.
- **Aba Escrever:** a Hiromi vê o significado em português (ou a leitura em romaji com □ no lugar do kanji), escreve com o dedo ou a caneta, vê o kanji certo com os traços animados na ordem e diz se acertou. Dá para **Refazer**: a 1ª tentativa é a que conta na revisão.
- **Pontilhado** (dentro de Escrever): mostra o kanji em pontinhos, com o começo de cada traço numerado, para treinar passando por cima. É treino: não conta como acerto nem erro.
- **Continua de onde parou:** a escrita tem memória própria, separada da leitura. A sessão traz até 5 kanji de outros dias, depois os que ela nunca escreveu. Dá para **Pular**, e escolher traço **Fino** ou **Grosso**.
- **Treino livre:** na lista do tema, tocar em um kanji abre a ficha dele, com treino só daquele, sem limite e sem mexer na revisão.
- **Backup do progresso** em arquivo .json (salvar e restaurar) e botão para reportar card com erro.
- **"Já domino essa parte"**, com opção de desfazer, para pular o que ela já conhece.
- Layout para celular, tablet em pé e deitado.

## Como usar
Abra o link acima. O progresso fica salvo no próprio aparelho (navegador); o backup em arquivo serve para trocar de aparelho.
Para rodar localmente, sirva a pasta com qualquer servidor estático (por exemplo `python -m http.server`), porque o app carrega o `kanji.json` por `fetch`.

## Arquivos
- `index.html`: o app inteiro (HTML, CSS e JavaScript).
- `strokes.json`: os traços (na ordem) de cada kanji, usados na aba Escrever; gerado por `tools/build_strokes.py` a partir do KanjiVG.
- `tools/`: gerador dos traços e testes (`python -m pytest tools`).
- `kanji.json`: os 2.136 kanjis com significado, leituras, traços, palavra de exemplo e tema.
- `apk/`: projeto para empacotar como APK Android (Capacitor), com notificações. Veja `apk/LEIA-ME.md`.

## De onde vêm os dados
Kanjis, traços e significados em inglês vêm do KANJIDIC2 e as palavras de exemplo do JMdict, ambos do Electronic Dictionary Research and Development Group (licença CC BY-SA 4.0). As leituras são as da tabela oficial de kanji jōyō, na versão do Kanjium (mifunetoshiro, CC BY-SA 4.0): https://github.com/mifunetoshiro/kanjium. O português e a divisão por temas nasceram de um modelo local e passaram por uma revisão geral em dezembro de 2026, feita com IA e conferida com os dicionários. Ainda pode haver erro: use o botão "Reportar erro".

Os traços e a ordem dos traços vêm do KanjiVG (© Ulrich Apel, CC BY-SA 3.0): https://kanjivg.tagaini.net

## Licença
Código: MIT. Os dados de dicionário seguem a licença CC BY-SA 4.0 do EDRDG.

Fonte do app: Nunito (licença OFL 1.1, em `fonts/OFL.txt`).
