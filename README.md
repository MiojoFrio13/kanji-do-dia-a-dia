# Kanji do Dia a Dia

Flashcards dos **2.136 kanjis de uso comum (jōyō)** para quem já sabe um pouco de japonês e esquece os kanjis do dia a dia. Feito para estudar uns 10 minutos por dia, no celular ou no tablet.

**Abrir:** https://miojofrio13.github.io/kanji-do-dia-a-dia/

## O que tem
- **Cards que viram:** de um lado o kanji, do outro o significado em português, as leituras ON e KUN e uma palavra de exemplo. Arrastar para a direita é "Já sei", para a esquerda é "Revisar".
- **16 baralhos por tema** (Números, Tempo, Pessoas, Corpo, Saúde, Comida...), cada um dividido em partes de 25 kanjis, mais um misto do dia, um baralho de erros e a revisão de tudo.
- **Revisão espaçada:** o que ela acerta volta em 1, 2, 4, 8, 16 e 32 dias; o que erra volta amanhã.
- **Tori, o passarinho:** mascote que comemora, cobra e faz piada. Tem sequência de dias com chama, meta diária de 20 cards e pontos.
- **Backup do progresso** em arquivo .json (salvar e restaurar) e botão para reportar card com erro.
- **"Já domino essa parte"**, com opção de desfazer, para pular o que ela já conhece.
- Layout para celular, tablet em pé e deitado.

## Como usar
Abra o link acima. O progresso fica salvo no próprio aparelho (navegador); o backup em arquivo serve para trocar de aparelho.
Para rodar localmente, sirva a pasta com qualquer servidor estático (por exemplo `python -m http.server`), porque o app carrega o `kanji.json` por `fetch`.

## Arquivos
- `index.html`: o app inteiro (HTML, CSS e JavaScript).
- `kanji.json`: os 2.136 kanjis com significado, leituras, traços, palavra de exemplo e tema.
- `apk/`: projeto para empacotar como APK Android (Capacitor), com notificações. Veja `apk/LEIA-ME.md`.

## De onde vêm os dados
Kanjis, leituras, traços e significados em inglês vêm do KANJIDIC2 e as palavras de exemplo do JMdict, ambos do Electronic Dictionary Research and Development Group (licença CC BY-SA 4.0). O português e a divisão por temas foram gerados com um modelo local e revisados por amostragem, então podem ter erros: o app tem o botão "Reportar erro neste card".

## Licença
Código: MIT. Os dados de dicionário seguem a licença CC BY-SA 4.0 do EDRDG.
