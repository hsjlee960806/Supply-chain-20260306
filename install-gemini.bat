@echo off
chcp 65001 >nul
echo.
echo ============================================
echo   Gemini CLI 安裝程式（純淨版 - NVM 相容）
echo ============================================
echo.

:: ---- 步驟 1：檢查 Node.js ----
echo [步驟 1] 正在檢查 Node.js...
where node >nul 2>&1
if errorlevel 1 goto :NO_NODE
for /f "delims=" %%v in ('node --version') do set NODE_VER=%%v
echo [完成] Node.js 版本：%NODE_VER%
echo.
goto :STEP2

:NO_NODE
echo.
echo [錯誤] 找不到 Node.js。
echo 請至 https://nodejs.org 安裝 Node.js（v20 以上版本）
echo 安裝完成後，請重新執行此批次檔。
goto :END

:: ---- 步驟 2：取得全域 npm 路徑 ----
:STEP2
echo [步驟 2] 正在取得 npm 全域路徑...
:: 使用 prefix 取得執行檔 (.cmd) 位置，使用 root 取得套件 (node_modules) 位置
for /f "delims=" %%i in ('npm prefix -g') do set "GLOBAL_PREFIX=%%i"
for /f "delims=" %%i in ('npm root -g') do set "GLOBAL_MODULES=%%i"
echo [完成] 執行檔路徑：%GLOBAL_PREFIX%
echo [完成] 套件庫路徑：%GLOBAL_MODULES%
echo.
goto :STEP3

:: ---- 步驟 3：檢查是否已安裝 ----
:STEP3
echo [步驟 3] 正在檢查是否已安裝 Gemini CLI...
if not exist "%GLOBAL_MODULES%\@google\gemini-cli" goto :NOT_INSTALLED
echo.
echo  ** Gemini CLI 已安裝！**
echo.
echo 若要重新安裝純淨版，必須先移除舊版本。
echo.
set /p "DO_UNINSTALL=立即執行解除安裝？(Y/N)："
if /I "%DO_UNINSTALL%"=="Y" goto :DO_UNINSTALL
echo.
echo 已取消，現有安裝未更動。
goto :END

:DO_UNINSTALL
echo.
echo 正在解除安裝 Gemini CLI...
call npm uninstall -g @google/gemini-cli >nul 2>&1

:: 強制清除殘留資料夾與指令檔 (解決 EPERM 與 NVM 路徑殘留問題)
if exist "%GLOBAL_MODULES%\@google\gemini-cli" rmdir /S /Q "%GLOBAL_MODULES%\@google\gemini-cli" >nul 2>&1
if exist "%GLOBAL_PREFIX%\gemini" del /F /Q "%GLOBAL_PREFIX%\gemini" >nul 2>&1
if exist "%GLOBAL_PREFIX%\gemini.cmd" del /F /Q "%GLOBAL_PREFIX%\gemini.cmd" >nul 2>&1
if exist "%GLOBAL_PREFIX%\gemini.ps1" del /F /Q "%GLOBAL_PREFIX%\gemini.ps1" >nul 2>&1

if exist "%GLOBAL_MODULES%\@google\gemini-cli" goto :UNINSTALL_FAIL
echo [完成] 解除安裝完成。
echo.
echo 按 Enter 繼續安裝純淨版，或關閉視窗取消。
pause >nul
echo.
echo ============================================
echo   繼續安裝中...
echo ============================================
echo.
goto :NOT_INSTALLED

:UNINSTALL_FAIL
echo [錯誤] 解除安裝未完全完成。
echo 請手動刪除資料夾：%GLOBAL_MODULES%\@google\gemini-cli
goto :END

:NOT_INSTALLED
echo [完成] 準備開始安裝。
echo.

:: ---- 步驟 4：取得 zip 或資料夾路徑 ----
:STEP4
echo [步驟 4] 請提供 gemini-cli-clean.zip 或已解壓縮的資料夾路徑。
powershell -NoProfile -Command "Write-Host ([char]0x63D0 + [char]0x793A + [char]0xFF1A + [char]0x5C0D + [char]0x6A94 + [char]0x6848 + [char]0x6216 + [char]0x8CC7 + [char]0x6599 + [char]0x593E + [char]0x6309 + [char]0x53F3 + [char]0x9375 + [char]0xFF0C + [char]0x9078 + [char]0x300C + [char]0x8907 + [char]0x88FD + [char]0x8DEF + [char]0x5F91 + [char]0x300D + [char]0x3002)"
echo.
set /p "INPUT_PATH=請輸入完整路徑："
set "INPUT_PATH=%INPUT_PATH:"=%"
powershell -NoProfile -Command "exit [int](-not (Test-Path -LiteralPath $env:INPUT_PATH))"
if errorlevel 1 goto :NO_INPUT
echo [完成] 已找到：%INPUT_PATH%
echo.

:: 判斷輸入的是 .zip 檔案還是資料夾
if /I "%INPUT_PATH:~-4%"==".zip" goto :IS_ZIP
goto :IS_FOLDER

:NO_INPUT
echo.
echo [錯誤] 找不到路徑：%INPUT_PATH%
echo 請確認路徑後重試。
goto :END

:: ---- 步驟 5：解壓縮 zip ----
:IS_ZIP
echo [步驟 5] 正在解壓縮 zip 檔案...
echo          此步驟可能需要 5-10 分鐘。
echo.
set "SRC_DIR=%TEMP%\gemini-cli-clean"
if exist "%SRC_DIR%" rmdir /S /Q "%SRC_DIR%"
mkdir "%SRC_DIR%"

:: 偵測 7-Zip
set "SEVENZIP="
where 7z >nul 2>&1
if not errorlevel 1 set "SEVENZIP=7z"
if "%SEVENZIP%"=="" if exist "C:\Program Files\7-Zip\7z.exe" set "SEVENZIP=C:\Program Files\7-Zip\7z.exe"
if "%SEVENZIP%"=="" if exist "C:\Program Files (x86)\7-Zip\7z.exe" set "SEVENZIP=C:\Program Files (x86)\7-Zip\7z.exe"
if not "%SEVENZIP%"=="" goto :EXTRACT_7ZIP

:EXTRACT_TAR
echo   [tar] 解壓縮中...
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; Add-Type -Assembly 'System.IO.Compression.FileSystem'; $zip = [IO.Compression.ZipFile]::OpenRead($env:INPUT_PATH); $total = $zip.Entries.Count; $zip.Dispose(); Write-Host ('  總檔案數：' + $total); $proc = Start-Process -FilePath 'tar' -ArgumentList @('-xf', $env:INPUT_PATH, '-C', $env:SRC_DIR) -WindowStyle Hidden -PassThru; while (!$proc.HasExited) { Start-Sleep -Milliseconds 800; $extracted = @(Get-ChildItem -LiteralPath $env:SRC_DIR -Recurse -File -ErrorAction SilentlyContinue).Count; $pct = [math]::Min([math]::Round($extracted/$total*100), 100); $line = '  [{0}%%] {1}/{2} 個檔案已解壓' -f $pct,$extracted,$total; Write-Host ([char]13 + $line.PadRight(50)) -NoNewline }; $extracted = @(Get-ChildItem -LiteralPath $env:SRC_DIR -Recurse -File -ErrorAction SilentlyContinue).Count; Write-Host ([char]13 + '  [完成] 已解壓 ' + $extracted + ' 個檔案。                              ')"

if errorlevel 1 goto :UNZIP_FAIL
echo.
goto :STEP6

:EXTRACT_7ZIP
echo   [7-Zip] 多執行緒解壓縮中...
powershell -NoProfile -ExecutionPolicy Bypass -Command "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; Add-Type -Assembly 'System.IO.Compression.FileSystem'; $zip = [IO.Compression.ZipFile]::OpenRead($env:INPUT_PATH); $total = $zip.Entries.Count; $zip.Dispose(); Write-Host ('  總檔案數：' + $total); $proc = Start-Process -FilePath $env:SEVENZIP -ArgumentList @('x', $env:INPUT_PATH, ('-o' + $env:SRC_DIR), '-y') -WindowStyle Hidden -PassThru; while (!$proc.HasExited) { Start-Sleep -Milliseconds 800; $extracted = @(Get-ChildItem -LiteralPath $env:SRC_DIR -Recurse -File -ErrorAction SilentlyContinue).Count; $pct = [math]::Min([math]::Round($extracted/$total*100), 100); $line = '  [{0}%%] {1}/{2} 個檔案已解壓' -f $pct,$extracted,$total; Write-Host ([char]13 + $line.PadRight(50)) -NoNewline }; $extracted = @(Get-ChildItem -LiteralPath $env:SRC_DIR -Recurse -File -ErrorAction SilentlyContinue).Count; Write-Host ([char]13 + '  [完成] 已解壓 ' + $extracted + ' 個檔案。                              ')"

if errorlevel 1 goto :UNZIP_FAIL
echo.
goto :STEP6

:IS_FOLDER
echo [步驟 5] 直接使用已解壓縮的資料夾，略過解壓縮步驟。
echo.
set "SRC_DIR=%INPUT_PATH%"
goto :STEP6

:UNZIP_FAIL
echo [錯誤] 解壓縮失敗。
goto :END

:: ---- 步驟 6：準備目標資料夾 ----
:STEP6
echo [步驟 6] 正在確認目標資料夾結構...
if not exist "%GLOBAL_PREFIX%" mkdir "%GLOBAL_PREFIX%" >nul 2>&1
if not exist "%GLOBAL_MODULES%\@google" mkdir "%GLOBAL_MODULES%\@google" >nul 2>&1
echo [完成] 資料夾結構已就緒。
echo.

:: ---- 步驟 7：複製 gemini 指令檔案 ----
:STEP7
echo [步驟 7] 正在複製 gemini 指令檔案...
copy /Y "%SRC_DIR%\gemini" "%GLOBAL_PREFIX%\gemini" >nul 2>&1
copy /Y "%SRC_DIR%\gemini.cmd" "%GLOBAL_PREFIX%\gemini.cmd" >nul 2>&1
copy /Y "%SRC_DIR%\gemini.ps1" "%GLOBAL_PREFIX%\gemini.ps1" >nul 2>&1
if not exist "%GLOBAL_PREFIX%\gemini.cmd" goto :COPY_FAIL
echo [完成] 複製完成。
echo.
goto :STEP8

:COPY_FAIL
echo [錯誤] 指令檔複製失敗，請確認 zip 或資料夾內容是否正確。
goto :END

:: ---- 步驟 8：複製 @google 資料夾 ----
:STEP8
echo [步驟 8] 正在複製 @google 套件內容...
echo          此步驟可能需要 10~20 分鐘。
echo.

:: 複製前確保目標為空
if exist "%GLOBAL_MODULES%\@google\gemini-cli" rmdir /S /Q "%GLOBAL_MODULES%\@google\gemini-cli" >nul 2>&1

:: robocopy /MT:16 + PS1 temp script for progress display
> "%TEMP%\gmn9.ps1" echo param([string]$src, [string]$dst)
>> "%TEMP%\gmn9.ps1" echo [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
>> "%TEMP%\gmn9.ps1" echo $total = @(Get-ChildItem -LiteralPath $src -Recurse -File).Count
>> "%TEMP%\gmn9.ps1" echo $label = "  " + [char]0x7E3D + [char]0x6A94 + [char]0x6848 + [char]0x6578 + [char]0xFF1A + $total
>> "%TEMP%\gmn9.ps1" echo Write-Host $label
>> "%TEMP%\gmn9.ps1" echo $args_rc = @($src, $dst, "/E", "/NFL", "/NDL", "/NJH", "/NJS", "/NP", "/MT:16")
>> "%TEMP%\gmn9.ps1" echo $proc = Start-Process -FilePath "robocopy" -ArgumentList $args_rc -WindowStyle Hidden -PassThru
>> "%TEMP%\gmn9.ps1" echo while (!$proc.HasExited) {
>> "%TEMP%\gmn9.ps1" echo     Start-Sleep -Milliseconds 800
>> "%TEMP%\gmn9.ps1" echo     $n = @(Get-ChildItem -LiteralPath $dst -Recurse -File -ErrorAction SilentlyContinue).Count
>> "%TEMP%\gmn9.ps1" echo     $p = [math]::Min([math]::Round($n * 100 / $total), 100)
>> "%TEMP%\gmn9.ps1" echo     $s = "  [" + $p + "%%] " + $n + "/" + $total + " " + [char]0x500B + [char]0x6A94 + [char]0x6848 + [char]0x5DF2 + [char]0x8907 + [char]0x88FD
>> "%TEMP%\gmn9.ps1" echo     $bar = [string][char]13 + $s.PadRight(50)
>> "%TEMP%\gmn9.ps1" echo     Write-Host $bar -NoNewline
>> "%TEMP%\gmn9.ps1" echo }
>> "%TEMP%\gmn9.ps1" echo $n = @(Get-ChildItem -LiteralPath $dst -Recurse -File -ErrorAction SilentlyContinue).Count
>> "%TEMP%\gmn9.ps1" echo $done = "  [" + [char]0x5B8C + [char]0x6210 + "] " + [char]0x5DF2 + [char]0x8907 + [char]0x88FD + " " + $n + " " + [char]0x500B + [char]0x6A94 + [char]0x6848 + [char]0x3002 + "              "
>> "%TEMP%\gmn9.ps1" echo $fin = [string][char]13 + $done
>> "%TEMP%\gmn9.ps1" echo Write-Host $fin
>> "%TEMP%\gmn9.ps1" echo exit [int]($proc.ExitCode -ge 8)

powershell -NoProfile -ExecutionPolicy Bypass -File "%TEMP%\gmn9.ps1" "%SRC_DIR%\node_modules\@google" "%GLOBAL_MODULES%\@google"
if errorlevel 1 goto :GOOGLE_FAIL
if not exist "%GLOBAL_MODULES%\@google\gemini-cli\dist\index.js" goto :GOOGLE_FAIL
del "%TEMP%\gmn9.ps1" >nul 2>&1
echo.
goto :STEP9

:GOOGLE_FAIL
echo.
echo [錯誤] 複製套件失敗或資料夾結構不正確。
goto :END

:: ---- 步驟 9：確認 PATH 並完成安裝 ----
:STEP9
echo [步驟 9] 正在確認 gemini 指令...
where gemini >nul 2>&1
if errorlevel 1 goto :ADD_PATH
echo [完成] 已在 PATH 中找到 gemini 指令。
echo.
echo ============================================
echo   安裝完成！
powershell -NoProfile -Command "Write-Host ('  ' + [char]0x8ACB + [char]0x91CD + [char]0x65B0 + [char]0x958B + [char]0x555F + ' CMD' + [char]0xFF0C + [char]0x8F38 + [char]0x5165 + ' gemini ' + [char]0x5373 + [char]0x53EF + [char]0x555F + [char]0x52D5 + [char]0x3002)"
echo ============================================
goto :END

:ADD_PATH
echo [設定] 正在將 %GLOBAL_PREFIX% 加入 PATH...
setx PATH "%PATH%;%GLOBAL_PREFIX%" >nul 2>&1
echo.
echo ============================================
echo   安裝完成！
echo   PATH 已更新。
echo   請關閉此視窗並重新開啟 CMD。
echo   然後輸入：gemini --version
echo ============================================

:END
echo.
powershell -NoProfile -Command "Write-Host ([char]0x6309 + [char]0x4EFB + [char]0x610F + [char]0x9375 + [char]0x95DC + [char]0x9589 + '...')"
pause >nul