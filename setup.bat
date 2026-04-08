@echo off
echo ============================================
echo  WebForge-Crew — Setup Inicial
echo ============================================
echo.

:: Crear entorno virtual
echo [1/4] Creando entorno virtual...
python -m venv .venv
call .venv\Scripts\activate.bat

:: Instalar dependencias
echo [2/4] Instalando dependencias...
pip install --upgrade pip
pip install -r requirements.txt

:: Copiar .env
echo [3/4] Configurando variables de entorno...
if not exist .env (
    copy .env.example .env
    echo     .env creado! Edita los valores segun tu proveedor de IA.
) else (
    echo     .env ya existe, no se sobreescribio.
)

:: Verificar Ollama
echo [4/4] Verificando Ollama...
ollama --version >nul 2>&1
if %errorlevel% == 0 (
    echo     Ollama detectado!
    echo     Descargando modelo llama3.2...
    ollama pull llama3.2
    echo     Descargando modelo codellama para el Developer...
    ollama pull codellama
) else (
    echo     AVISO: Ollama no encontrado.
    echo     Descargalo desde: https://ollama.com
    echo     Luego ejecuta: ollama pull llama3.2 ^& ollama pull codellama
)

echo.
echo ============================================
echo  Setup completado!
echo  Ejecuta: python main.py
echo ============================================
pause
