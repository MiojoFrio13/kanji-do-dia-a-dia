# Aba "Escrever" no Kanji do Dia a Dia (design curto)

**Porquê:** a Hiromi já sabe japonês, mas esquece como se escreve cada kanji. Os cards treinam reconhecer; falta treinar a mão.

**Objetivo:** aba que dá o desafio (português ou romaji com □), ela escreve com o dedo, vê o certo animado e decide se acertou. Pode refazer se errar.
**Fora de escopo:** corrigir a forma ou a ordem dos traços automaticamente. Só se compara o número de traços com `tr`.
**Anti-objetivo:** quebrar o gesto de deslizar dos cards, ou deixar o app mais lento ou dependente de internet.

## Abordagens
1. Ela se avalia + demonstração (escolhida em parte)
2. **Igual a 1 + checagem do número de traços (escolhida)**
3. Correção automática de forma/ordem (descartada: erra com letra de mão, caro, precisa de reconhecimento)

## Comportamento
- Desafio: português, romaji (palavra de exemplo com □ no lugar do kanji) ou alternado.
- Área quadrada com guia em cruz; Desfazer, Limpar, contador de traços.
- "Ver resposta": mostra o kanji certo com traços animados e coloridos na ordem, mais o aviso "fez N, o certo são M".
- Depois da resposta: Rever traços, **Refazer**, Errei, Acertei.
- **Refazer** (minha decisão): limpa o desenho, esconde a resposta e deixa tentar de novo o mesmo kanji, de cabeça. O resultado que alimenta a revisão espaçada é o da **primeira tentativa** (Acertei/Errei); refazer é só treino extra e mostra "tentativa 2, 3...".
- Acertei/Errei alimentam a revisão espaçada e o baralho de erros que já existem (mesmo estado `S` e mesmo `commit`).
- Detalhe do Refazer (minha decisão): na 1ª tentativa os botões são Rever traços, Refazer, Errei, Acertei. Tocar em **Refazer** conta como erro da 1ª tentativa (o kanji volta amanhã) e **não** reentra na fila da sessão, porque ela já está refazendo agora. Da 2ª tentativa em diante os botões são Rever traços, Refazer, Próximo.
- Número de traços (minha decisão): compara com o tamanho da lista do KanjiVG quando existe, porque é o que a animação mostra; se divergir do `tr`, o relatório do script lista para o Junji ver.

## Dados e custo
- `strokes.json` gerado uma vez do KanjiVG (CC BY-SA 3.0), guardado no repositório, carregado só ao abrir a aba. Sem IA e sem internet no uso.
- Créditos do KanjiVG no README e no rodapé.

## Regras do projeto
Toda mudança atualiza o repositório e o card da Central juntos. Nada é apagado sem autorização.

## Em aberto para o plano
Como a aba se liga ao estado de revisão (`S`) e ao baralho já escolhido em `index.html`; separar a tela de desenho do gesto de deslizar dos cards.
