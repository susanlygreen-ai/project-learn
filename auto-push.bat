@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo   Auto Git Push
echo   %cd%
echo ========================================
echo.

if not exist ".git" (
    echo [错误] 当前目录还不是 Git 仓库。
    echo.
    echo 请先在本目录执行：
    echo   git init
    echo   git branch -M main
    echo   git remote add origin ^<你的仓库地址^>
    echo.
    pause
    exit /b 1
)

git add .
if errorlevel 1 (
    echo [错误] git add 失败。
    pause
    exit /b 1
)

git commit -m "Auto update: %date% %time%"
if errorlevel 1 (
    echo [提示] 没有新的改动需要提交（或 commit 未成功）。
    echo.
)

git push origin main
if errorlevel 1 (
    echo [错误] git push 失败。
    echo 请检查：远程地址、分支名是否为 main、网络与登录权限。
    pause
    exit /b 1
)

echo.
echo [完成] 已推送到 origin main
pause
