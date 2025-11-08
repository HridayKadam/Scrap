#!/bin/bash

echo "========================================"
echo "Pushing code to GitHub"
echo "========================================"
echo ""

# Check if git is initialized
if [ ! -d .git ]; then
    echo "Initializing git repository..."
    git init
    echo ""
fi

# Add all files
echo "Adding files to git..."
git add .

# Commit changes
echo ""
echo "Committing changes..."
git commit -m "Initial commit: E-commerce scraper for Swiggy, Zepto, and Instamart"

# Add remote (if not exists)
echo ""
echo "Checking remote repository..."
if ! git remote | grep -q "origin"; then
    echo "Adding remote repository..."
    git remote add origin https://github.com/hridaykadam/Scrap.git
    echo "Remote added: https://github.com/hridaykadam/Scrap.git"
else
    echo "Remote already exists"
fi

# Push to GitHub
echo ""
echo "Pushing to GitHub..."
echo ""
git branch -M main
git push -u origin main

echo ""
echo "========================================"
echo "Done! Check your GitHub repository"
echo "========================================"

