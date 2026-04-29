@echo off
chcp 65001 >nul
echo 正在安装依赖...
python -m pip install -r requirements.txt
echo 正在启动电竞馆 AI 智能运营助手...
python app.py
pause
