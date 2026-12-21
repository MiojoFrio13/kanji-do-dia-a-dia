# APK do Kanji do Dia a Dia

Empacota o app web (`index.html`, `kanji.json` e `strokes.json` da pasta de cima) com o Capacitor. Dentro do APK funcionam as
notificações do Tori (todo dia às 9h, 15h e 19h30) e o backup em arquivo .json com a tela de compartilhar do Android.

## Para gerar o APK
1. Instale o Node 24 ou mais novo e o Android Studio.
2. Dê dois cliques em `montar.bat`. Ele copia o app, instala tudo e abre o Android Studio.
3. Espere o "Gradle sync" terminar.
4. Menu **Build > Build Bundle(s) / APK(s) > Build APK(s)** e depois **locate**: o arquivo é `app-debug.apk`.
5. Mande o APK ao celular e instale (o Android pede para liberar "instalar apps desconhecidos").

## Atualizar depois
Edite `index.html` / `kanji.json` / `strokes.json` na pasta de cima, rode `montar.bat` de novo e gere o APK outra vez.
Se instalar por cima (mesmo appId), o progresso é mantido. Se desinstalar, só o backup .json salva.

O APK de teste (debug) é para uso pessoal. Ele ainda não foi compilado nem testado em um celular.
