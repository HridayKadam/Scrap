@echo off
echo ========================================
echo Pushing code to GitHub
echo ========================================
echo.

REM Check if git is initialized
if not exist .git (
    echo Initializing git repository...
    git init
    echo.
)

REM Add all files
echo Adding files to git...
git add .

REM Commit changes
echo.
echo Committing changes...
git commit -m "Initial commit: E-commerce scraper for Swiggy, Zepto, and Instamart"

REM Add remote (if not exists)
echo.
echo Checking remote repository...
git remote -v | findstr "origin" >nul
if errorlevel 1 (
    echo Adding remote repository...
    git remote add origin https://github.com/hridaykadam/Scrap.git
    echo Remote added: https://github.com/hridaykadam/Scrap.git
) else (
    echo Remote already exists
)

REM Push to GitHub
echo.
echo Pushing to GitHub...
echo.
git branch -M main
git push -u origin main

echo.
echo ========================================
echo Done! Check your GitHub repository
echo ========================================
pause

