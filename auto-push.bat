@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo   Auto Git Push
echo   %cd%
echo ========================================
echo.

if not exist ".git" (
    echo [错误] 当前目录还不是 Git 仓库。 [cite: 2]
    echo.
    echo 请先在本目录执行：
    echo   git init
    echo   git branch -M main
    echo   git remote add origin ^<你的仓库地址^>
    echo.
    pause
    exit /b 1
)

echo [1/3] 正在暂存所有更改...
git add .
if errorlevel 1 (
    echo [错误] git add 失败。 [cite: 3]
    pause
    exit /b 1
)

:: 【修复Bug】处理时间，防止上午时间带空格导致 commit 失败
set current_time=%time%
set current_time=%current_time: =0%
:: 提取干净的 日期 
set commit_msg=Auto update: %date% %current_time:~0,5%

echo [2/3] 正在提交更改...
git commit -m "%commit_msg%"
if errorlevel 1 (
    echo [提示] 没有新的改动需要提交。
    echo.
)

echo [3/3] 正在推送到 GitHub...
:: 自动获取当前本地分支的名字并赋值给变量 current_branch
for /f "tokens=*" %%i in ('git branch --show-current') do set current_branch=%%i

git push origin %current_branch%
if errorlevel 1 (
    echo [错误] git push 失败。
    echo 请检查：远程地址、网络与登录权限。
    pause
    exit /b 1
)

echo.
echo [完成] 已推送到 origin %current_branch% [cite: 4]
echo.
echo 🕒 提示：无需按任意键，窗口将在 5 秒后自动关闭...
timeout /t 5 >nul
exit /b 0