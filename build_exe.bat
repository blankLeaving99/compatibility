@echo off
echo === Building PersonalityTestSuite.exe ===
pyinstaller --noconfirm --clean --name "PersonalityTestSuite" --windowed --onefile --icon "static/image.ico" --add-data "app;app" --add-data "static;static" main.py
echo.
echo === Done! Output: dist\PersonalityTestSuite.exe ===
pause
