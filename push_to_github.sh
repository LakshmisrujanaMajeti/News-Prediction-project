#!/bin/bash

echo "============================================"
echo "Pushing Fake News Detection Project to GitHub"
echo "============================================"

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "Git is not installed. Please install Git first."
    echo "Download from: https://git-scm.com/downloads"
    exit 1
fi

# Initialize git repository
echo "Initializing git repository..."
git init

# Configure git
git config user.name "LakshmisrujanaMajeti"
git config user.email "your-email@example.com"

# Add all files
echo "Adding files to repository..."
git add .

# Create initial commit
echo "Creating initial commit..."
git commit -m "Initial commit: Fake News Detection Project with AI, ML, Voice Input, and Image Upload"

# Add remote repository
echo "Adding remote repository..."
git remote add origin https://github.com/LakshmisrujanaMajeti/News-Prediction-project.git

# Push to GitHub
echo "Pushing to GitHub..."
git push -u origin master

if [ $? -ne 0 ]; then
    echo ""
    echo "If you get authentication error, try:"
    echo "1. Generate GitHub token: https://github.com/settings/tokens"
    echo "2. Use: git push https://YOUR_TOKEN@github.com/LakshmisrujanaMajeti/News-Prediction-project.git"
    echo ""
    echo "OR use GitHub Desktop: https://desktop.github.com/"
fi

echo ""
echo "============================================"
echo "Project ready for GitHub!"
echo "============================================"
echo ""
echo "Manual steps if automatic push fails:"
echo "1. Open GitHub Desktop or Git Bash"
echo "2. Navigate to: $(pwd)"
echo "3. Run these commands:"
echo "   git init"
echo "   git add ."
echo "   git commit -m 'Initial commit'"
echo "   git remote add origin https://github.com/LakshmisrujanaMajeti/News-Prediction-project.git"
echo "   git push -u origin master"