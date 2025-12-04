# run.ps1
# Script para Windows PowerShell que prepara el entorno (venv) e inicia la app Flask.
# Uso: abrir PowerShell en la carpeta del proyecto y ejecutar: .\run.ps1

$ErrorActionPreference = 'Stop'

try {
    $projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Definition
    Set-Location $projectRoot

    Write-Host "Proyecto: $projectRoot" -ForegroundColor Cyan

    if (-Not (Test-Path ".\venv\Scripts\Activate.ps1")) {
        Write-Host "No existe 'venv'. Creando entorno virtual..." -ForegroundColor Yellow
        python -m venv venv
        Write-Host "Entorno virtual creado." -ForegroundColor Green
        Write-Host "Activando entorno y actualizando pip e instalando dependencias..." -ForegroundColor Yellow
        & .\venv\Scripts\Activate.ps1
        python -m pip install --upgrade pip
        if (Test-Path ".\requirements.txt") {
            pip install -r .\requirements.txt
        } else {
            Write-Host "No se encontró requirements.txt. Omite la instalación de dependencias." -ForegroundColor Yellow
        }
    } else {
        Write-Host "Activando entorno virtual existente..." -ForegroundColor Green
        & .\venv\Scripts\Activate.ps1
    }

    Write-Host "Asegúrate de que MySQL (XAMPP) esté corriendo antes de continuar." -ForegroundColor Yellow
    Write-Host "Iniciando la aplicación Flask..." -ForegroundColor Cyan

    python .\app.py
}
catch {
    Write-Host "Ocurrió un error: $_" -ForegroundColor Red
    exit 1
}
