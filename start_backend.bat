@echo off
echo ============================================
echo 启动AI论文分析系统后端服务
echo ============================================
echo.

cd /d "%~dp0backend"

if not exist "venv" (
    echo 正在创建虚拟环境...
    python -m venv venv
    echo 虚拟环境创建完成
)

echo 正在激活虚拟环境...
call venv\Scripts\activate.bat

if not exist "venv\Lib\site-packages\fastapi" (
    echo 正在安装依赖...
    pip install -r requirements.txt
    echo 依赖安装完成
)

if not exist ".env" (
    if exist ".env.example" (
        echo 正在创建环境配置文件...
        copy .env.example .env
        echo 请编辑 .env 文件配置您的OpenAI API密钥
    )
)

echo 正在启动后端服务...
echo 服务地址: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo.

python run.py

pause
