@echo off
cd /d "%~dp0"
python -m pip install -r requirements.txt
echo Create admin once with: python web/create_admin.py
python web/app.py
pause
