#!/bin/bash

echo "🚀 DFES Real Data Pipeline - Complete ML Training"
echo "=================================================="

# Check if we're in the right directory
if [ ! -f "app.py" ]; then
    echo "❌ Please run this script from the backend directory"
    exit 1
fi

echo ""
echo "📊 Step 1: Collecting real historical data..."
echo "   This may take several minutes depending on API availability"
python3 collect_real_data.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Data collection successful!"
    echo ""
    echo "🤖 Step 2: Training advanced ML model..."
    echo "   This will train multiple algorithms and select the best one"
    python3 train_advanced_model.py
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "🎉 Pipeline complete! Your model is now trained on real data."
        echo ""
        echo "📁 Files created:"
        echo "   - data/real_combined_data.csv (combined dataset)"
        echo "   - data/dataset_summary.json (data statistics)"
        echo "   - model/advanced_fire_model.joblib (best model)"
        echo "   - model/feature_importance.csv (feature rankings)"
        echo ""
        echo "🚀 To use the new model:"
        echo "   1. Restart your Flask API: python3 app.py"
        echo "   2. The API will automatically use the new model"
        echo "   3. Check predictions for improved accuracy"
    else
        echo ""
        echo "❌ Model training failed. Check the error messages above."
        echo "   You can still use the existing model."
    fi
else
    echo ""
    echo "❌ Data collection failed. Check the error messages above."
    echo "   You can still use the existing synthetic data."
fi

echo ""
echo "📚 For more information, see README_REAL_DATA.md"




