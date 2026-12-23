# AESTECH (protótipo)

## Preparar (Windows 10/11 64 bits, Python 3.11)
1. Descarregue de https://alphacephei.com/vosk/models:
   - `vosk-model-small-pt-0.3` -> extraia para `models\pt`
   - `vosk-model-small-en-us-0.15` -> extraia para `models\en`
   (os ficheiros do modelo ficam diretamente dentro de `pt` e `en`)
2. Execute `build.bat`. O resultado fica em `dist\`.
3. Em `dist\`: `AESTECH.exe --enroll` (cadastra o rosto), depois `AESTECH.exe --install` (arranque automático; `--uninstall` remove).
4. Abra `AESTECH.exe`.

Ao distribuir, copie o .exe juntamente com a pasta `models`.

## Usar
- "assistente, desligar o computador" -> "sim" -> 10 s para dizer "cancelar"
- "computer, restart" -> "yes"
- "assistente, fechar o chrome", "assistente, abrir youtube", "assistente, que horas são"

## Idiomas e configuração
`%APPDATA%\AESTECH\config.json`: `"idiomas": ["pt"]`, `["en"]` ou ambos (usa mais memória e CPU).
Programas e sites só funcionam se estiverem nas listas. Reinicie após editar.
Para a voz em português, instale a voz pt-BR nas definições de idioma do Windows.

## Problemas
Veja `%APPDATA%\AESTECH\aestech.log`. Confirme as permissões de microfone e câmera no Windows.
