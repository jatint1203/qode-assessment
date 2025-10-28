# Installation Guide

## Quick Start

Follow these steps to set up and run the Market Intelligence System.

## Prerequisites

Before installing, ensure you have:

1. **Python 3.8 or higher**
   ```bash
   python --version
   ```

2. **Google Chrome Browser**
   - Download from: https://www.google.com/chrome/

3. **ChromeDriver**
   - Download from: https://chromedriver.chromium.org/
   - Version must match your Chrome browser
   - Place in system PATH or project directory

## Step-by-Step Installation

### 1. Clone the Repository

```bash
cd /path/to/your/projects
git clone <repository-url>
cd Qode
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

This installs:
- selenium
- pandas
- numpy
- pyarrow
- scikit-learn
- matplotlib
- seaborn

### 4. Set Up ChromeDriver

#### Option A: Download ChromeDriver

```bash
# Download ChromeDriver (Linux/Mac)
wget https://chromedriver.chromium.org/downloads
# Or use ChromeDriver Manager
```

#### Option B: Let Selenium Handle It (Recommended)

The code will attempt to use ChromeDriver automatically. If issues occur, manually download and add to PATH.

### 5. (Optional) Configure Twitter Authentication

If you want to scrape real Twitter data:

```bash
# Set environment variables
export TWITTER_USERNAME="your_username"
export TWITTER_PASSWORD="your_password"
```

**Note**: If credentials are not provided, the system will use sample data automatically.

### 6. Verify Installation

```bash
# Test the installation
python test_full_pipeline.py
```

You should see:
- ✓ Sample data generated
- ✓ Data cleaned successfully
- ✓ Signals generated
- ✓ Visualizations created

## Running the System

### Basic Run

```bash
python main.py
```

This will:
1. Attempt to scrape Twitter (or use sample data if no credentials)
2. Clean and process the data
3. Generate trading signals
4. Create visualizations
5. Save results to Parquet files

### Output Files

After running, you'll have:

```
storage/
├── tweets_[timestamp].parquet        # Clean tweet data
└── tweets_with_signals.parquet       # Tweets + signals

analysis/
├── plots/
│   ├── sentiment_distribution.png
│   ├── engagement_analysis.png
│   ├── signal_timeline.png
│   └── aggregated_signals.png
└── summary_report.json               # Summary statistics

logs/
└── main.log                          # Execution log
```

## Troubleshooting

### Issue: ChromeDriver not found

**Solution**: Download ChromeDriver matching your Chrome version:
```bash
# Check Chrome version
google-chrome --version

# Download matching ChromeDriver
# https://chromedriver.chromium.org/downloads
```

### Issue: Import errors

**Solution**: Ensure virtual environment is activated and dependencies installed:
```bash
pip install -r requirements.txt
```

### Issue: No tweets collected

**Solution**: Set Twitter credentials or ensure sample data generator works:
```bash
# Check sample data
python utils/sample_data_generator.py
```

### Issue: Permission denied

**Solution**: Make setup script executable:
```bash
chmod +x setup.sh
```

## Development Setup

For development with additional tools:

```bash
# Install development dependencies
pip install pylint black pytest

# Format code
black .

# Lint code
pylint main.py
```

## Docker Setup (Optional)

If you prefer Docker:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

Build and run:
```bash
docker build -t market-intelligence .
docker run -v $(pwd)/storage:/app/storage market-intelligence
```

## Next Steps

After successful installation:

1. Read `README.md` for project overview
2. Read `DOCUMENTATION.md` for detailed technical docs
3. Run `python main.py` to execute the pipeline
4. Check `analysis/plots/` for visualizations
5. Review `analysis/summary_report.json` for insights

## Support

For issues or questions:
1. Check `logs/main.log` for error details
2. Review `DOCUMENTATION.md` for technical details
3. Ensure all prerequisites are met

## System Requirements

- **OS**: Linux, macOS, or Windows
- **Python**: 3.8+
- **RAM**: Minimum 4GB (8GB recommended)
- **Disk**: 500MB free space
- **Internet**: Required for Twitter scraping (optional)

