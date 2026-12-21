@echo off
REM Cria/atualiza o projeto Android. Precisa de Node 24+ e Android Studio.
if not exist www mkdir www
copy /Y ..\index.html www\index.html
copy /Y ..\kanji.json www\kanji.json
copy /Y ..\strokes.json www\strokes.json
xcopy /Y /I ..\fonts www\fonts
call npm install
if not exist android call npx cap add android
call npx cap sync android
call npx cap open android
