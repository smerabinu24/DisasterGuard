# DFES Real Data Pipeline - Windows PowerShell Version
# Run this script in PowerShell (right-click -> "Run with PowerShell")

Write-Host "🚀 DFES Real Data Pipeline - Complete ML Training" -ForegroundColor Cyan
Write-Host "=================================================" -ForegroundColor Cyan

# Check if we're in the right directory
if (-not (Test-Path "app.py")) {
    Write-Host "❌ Please run this script from the backend directory" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "📊 Step 1: Collecting real historical data..." -ForegroundColor Yellow
Write-Host "   This may take several minutes depending on API availability" -ForegroundColor Gray

# Run data collection
try {
    python collect_real_data.py
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "✅ Data collection successful!" -ForegroundColor Green
        Write-Host ""
        Write-Host "🤖 Step 2: Training advanced ML model..." -ForegroundColor Yellow
        Write-Host "   This will train multiple algorithms and select the best one" -ForegroundColor Gray
        
        # Run model training
        python train_advanced_model.py
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "🎉 Pipeline complete! Your model is now trained on real data." -ForegroundColor Green
            Write-Host ""
            Write-Host "📁 Files created:" -ForegroundColor Cyan
            Write-Host "   - data\real_combined_data.csv (combined dataset)" -ForegroundColor White
            Write-Host "   - data\dataset_summary.json (data statistics)" -ForegroundColor White
            Write-Host "   - model\advanced_fire_model.joblib (best model)" -ForegroundColor White
            Write-Host "   - model\feature_importance.csv (feature rankings)" -ForegroundColor White
            Write-Host ""
            Write-Host "🚀 To use the new model:" -ForegroundColor Yellow
            Write-Host "   1. Restart your Flask API: python app.py" -ForegroundColor White
            Write-Host "   2. The API will automatically use the new model" -ForegroundColor White
            Write-Host "   3. Check predictions for improved accuracy" -ForegroundColor White
        } else {
            Write-Host ""
            Write-Host "❌ Model training failed. Check the error messages above." -ForegroundColor Red
            Write-Host "   You can still use the existing model." -ForegroundColor Yellow
        }
    } else {
        Write-Host ""
        Write-Host "❌ Data collection failed. Check the error messages above." -ForegroundColor Red
        Write-Host "   You can still use the existing synthetic data." -ForegroundColor Yellow
    }
} catch {
    Write-Host ""
    Write-Host "❌ Error running pipeline: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "📚 For more information, see README_REAL_DATA.md" -ForegroundColor Cyan
Read-Host "Press Enter to exit"




