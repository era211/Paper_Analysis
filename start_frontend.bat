@echo off
echo ============================================
echo 启动AI论文分析系统前端服务
echo ============================================
echo.

cd /d "%~dp0frontend"

if not exist "node_modules" (
    echo 正在安装依赖...
    npm install
    echo 依赖安装完成
)

echo 正在启动前端服务...
echo 服务地址: http://localhost:5173
echo.

npm run dev

pause
