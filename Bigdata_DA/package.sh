#!/bin/bash

echo "Creating Supplier Risk Monitoring System package..."

PROJECT_NAME="supplier-risk-monitoring"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
ZIP_NAME="${PROJECT_NAME}_${TIMESTAMP}.zip"

FILES_TO_PACKAGE=(
    "backend/"
    "frontend/"
    "data/"
    "tests/"
    "requirements.txt"
    "README.md"
    "QUICKSTART.md"
    ".env.example"
)

echo "Packaging files..."
zip -r "$ZIP_NAME" "${FILES_TO_PACKAGE[@]}" -x "*.pyc" "*__pycache__*" "*.pkl"

echo ""
echo "✓ Package created: $ZIP_NAME"
echo ""
echo "Package contents:"
unzip -l "$ZIP_NAME" | head -20
echo ""
echo "Total size:"
ls -lh "$ZIP_NAME"
