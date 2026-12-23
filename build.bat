@echo off
py -3.11 -m venv .venv || exit /b 1
call .venv\Scripts\activate.bat
pip install -r requirements.txt || exit /b 1
pyinstaller --noconfirm --clean --onefile --noconsole --name AESTECH ^
  --collect-all vosk --collect-data cv2 ^
  --hidden-import win32com.client --hidden-import pythoncom --hidden-import win32crypt ^
  --exclude-module matplotlib --exclude-module scipy --exclude-module pandas --exclude-module PIL ^
  main.py || exit /b 1
xcopy /E /I /Y models dist\models
