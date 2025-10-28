# Market Intelligence System - Complete Documentation

## Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Module Details](#module-details)
4. [Data Flow](#data-flow)
5. [Implementation Details](#implementation-details)
6. [Usage Guide](#usage-guide)
7. [Testing](#testing)

## Project Overview

This is a comprehensive Market Intelligence System designed to:
- Scrape Twitter/X for Indian stock market discussions
- Process and clean the data efficiently
- Convert text to quantitative trading signals using NLP
- Generate visualizations and insights
- Store data in an optimized format

### Key Technologies
- **Python 3.8+**: Core language
- **Selenium**: Web scraping and automation
- **pandas**: Data processing and manipulation
- **scikit-learn**: Machine learning (TF-IDF)
- **matplotlib/seaborn**: Data visualization
- **PyArrow**: Parquet file format

### Target Market
Indian stock markets with focus on:
- #nifty50 - Nifty 50 index
- #sensex - BSE Sensex index
- #banknifty - Bank Nifty index
- #intraday - Intraday trading discussions

## Architecture

### System Components

```
┌─────────────────────────────────────────────────────────┐
│                  Market Intelligence System             │
└─────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌───────────────┐   ┌──────────────┐   ┌──────────────┐
│   Scraper     │   │ Data Cleaner │   │   Storage   │
│  (Selenium)   │──▶│   (Unicode)   │──▶│  (Parquet)  │
└───────────────┘   └──────────────┘   └──────────────┘
                                               │
                                               ▼
                                    ┌───────────────────┐
                                    │ Signal Generator  │
                                    │  (TF-IDF/Sent.)   │
                                    └───────────────────┘
                                               │
                                               ▼
                                    ┌───────────────────┐
                                    │  Visualizer       │
                                    │  (Matplotlib)     │
                                    └───────────────────┘
```

### Design Principles
1. **Modularity**: Each component is independent and testable
2. **Scalability**: Supports 10x data growth
3. **Efficiency**: Memory-efficient processing
4. **Maintainability**: Clean code with proper error handling

## Module Details

### 1. Twitter Scraper (`scrapers/twitter_scraper.py`)

**Purpose**: Collect tweets from Twitter/X for specified hashtags

**Key Features**:
- Selenium-based scraping with anti-bot measures
- Human-like delays and behavior simulation
- Automatic login capability
- Progress saving

**Key Methods**:
```python
class TwitterScraper:
    def __init__(self, username=None, password=None)
    def _init_driver()          # Initialize Chrome with anti-detection
    def login_to_twitter()       # Login with credentials
    def search_and_scrape()      # Scrape specific hashtag
    def collect_all_hashtags()   # Collect from all hashtags
```

**Anti-Bot Measures**:
- Random user-agent
- Human-like delays (1-8 seconds)
- Realistic scrolling behavior
- WebDriver stealth techniques

### 2. Data Cleaner (`data_processors/cleaner.py`)

**Purpose**: Clean and normalize tweet data

**Key Features**:
- Unicode normalization (NFKD)
- Engagement metric parsing (K/M suffixes)
- Deduplication by tweet_id
- Special character handling

**Key Methods**:
```python
class DataCleaner:
    def clean_text()            # Normalize text
    def parse_engagement_count() # Parse "1.2K" → 1200
    def normalize_tweet()       # Clean single tweet
    def deduplicate_tweets()   # Remove duplicates
    def clean_all()            # Clean all tweets
```

**Example**: `"1.2K likes"` → `1200` (integer)

### 3. Data Storage (`storage/data_storage.py`)

**Purpose**: Efficient data storage and retrieval

**Key Features**:
- Parquet format with Snappy compression
- Columnar storage for efficiency
- Automatic schema handling
- DataFrame conversion

**Benefits of Parquet**:
- ~70% storage reduction
- Fast columnar reads
- Built-in compression
- Schema preservation

### 4. Signal Generator (`analysis/signal_generator.py`)

**Purpose**: Convert text to trading signals

**Key Features**:
- TF-IDF vectorization
- Sentiment analysis (bullish/bearish/neutral)
- Volume scoring
- Composite signal generation
- Signal aggregation with confidence

**Signal Calculation**:
```
1. Sentiment Score: Based on keywords (buy/sell/bull/bear)
2. Volume Score: Log-normalized engagement metrics
3. Composite Signal: sentiment × (1 + volume_score)
4. Normalized Signal: Scale to [-1, 1]
5. Final Signal: BUY/SELL/HOLD based on thresholds
```

**Keywords**:
- Bullish: buy, bull, bullish, uptrend, rally, gain, profit, win, long
- Bearish: sell, bear, bearish, downtrend, crash, loss, short, fall
- Neutral: hold, wait, watch, stable, neutral

### 5. Data Visualizer (`analysis/visualizer.py`)

**Purpose**: Generate visualizations and insights

**Features**:
- Memory-efficient plotting
- Data sampling for large datasets (max 10K samples)
- Time-series analysis
- Multi-panel layouts

**Generated Charts**:
1. Sentiment Distribution
2. Engagement Analysis
3. Signal Timeline
4. Aggregated Signals

## Data Flow

```
┌─────────────┐
│  Twitter/X  │
└──────┬──────┘
       │ Scrape tweets
       ▼
┌─────────────────┐
│ Twitter Scraper  │──┐
│ (Selenium)       │  │ 2000+ tweets
└─────────────────┘  │
                      ▼
┌──────────────────────────────┐
│      Data Cleaner            │
│  - Unicode normalization     │
│  - Parse engagement metrics   │
│  - Deduplication             │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│      Data Storage            │
│  - Save to Parquet format    │
│  - Compress with Snappy      │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│    Signal Generator          │
│  - TF-IDF features           │
│  - Sentiment analysis        │
│  - Volume scoring            │
│  - Generate signals          │
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│      Visualizer              │
│  - Create plots              │
│  - Generate insights         │
└──────────────────────────────┘
```

## Implementation Details

### Time Complexity Analysis

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| Data Cleaning | O(n) | Linear scan through tweets |
| Deduplication | O(n) | Set lookup for tweet_id |
| TF-IDF | O(n×m) | n=tweets, m=vocabulary |
| Signal Generation | O(n) | Single pass through data |
| Aggregation | O(n) | Groupby operation |

### Space Complexity

- **Memory**: Streaming processing prevents full data load
- **Storage**: Parquet compression reduces disk usage by ~70%
- **Scalability**: Architecture supports 10x data growth

### Error Handling

- Try-except blocks in critical sections
- Graceful fallback to sample data
- Comprehensive logging
- Progress saving for resume capability

## Usage Guide

### Basic Usage

```bash
# Run complete pipeline
python main.py
```

This executes:
1. Data collection (500 tweets per hashtag)
2. Data cleaning and normalization
3. Signal generation
4. Visualization
5. Summary report

### Advanced Usage

#### Custom Tweet Count
```python
system = MarketIntelligenceSystem()
system.run_collection(tweets_per_hashtag=1000)
```

#### Individual Components
```python
# 1. Scrape data
scraper = TwitterScraper()
scraper._init_driver()
tweets = scraper.collect_all_hashtags(500)
scraper.close()

# 2. Clean data
cleaner = DataCleaner()
cleaned = cleaner.clean_all(tweets)

# 3. Generate signals
storage = DataStorage()
df = storage.convert_to_dataframe(cleaned)
generator = SignalGenerator()
df_with_signals = generator.generate_signals(df)

# 4. Visualize
visualizer = DataVisualizer()
visualizer.create_all_visualizations(df_with_signals)
```

### Environment Variables

For Twitter authentication (optional):
```bash
export TWITTER_USERNAME="your_username"
export TWITTER_PASSWORD="your_password"
```

If not provided, system uses sample data automatically.

## Testing

### Running Tests

```bash
# Test full pipeline
python test_full_pipeline.py

# Test scraper
python test_scraper.py
```

### Test Coverage

- ✅ Data loading and cleaning
- ✅ Storage in Parquet format
- ✅ Signal generation
- ✅ Visualization creation
- ✅ Error handling

### Expected Output

When running `test_full_pipeline.py`:
- 2000 sample tweets processed
- All signals generated (BUY/SELL/HOLD)
- 4 visualizations created
- Summary report generated

## File Structure

```
Qode/
├── main.py                      # Main execution entry point
├── requirements.txt             # Python dependencies
├── setup.sh                     # Setup script
├── README.md                    # Project overview
├── DOCUMENTATION.md             # This file (detailed docs)
│
├── scrapers/
│   ├── __init__.py
│   └── twitter_scraper.py      # Twitter scraping logic
│
├── data_processors/
│   ├── __init__.py
│   └── cleaner.py              # Data cleaning & normalization
│
├── storage/
│   ├── __init__.py
│   └── data_storage.py         # Parquet storage operations
│
├── analysis/
│   ├── __init__.py
│   ├── signal_generator.py     # Signal generation & TF-IDF
│   └── visualizer.py           # Plotting & visualization
│
├── utils/
│   ├── __init__.py
│   └── sample_data_generator.py # Generate test data
│
├── logs/                        # Log files (generated)
├── storage/                     # Data files (generated)
└── analysis/plots/              # Visualizations (generated)
```

## Performance Metrics

Based on test runs with 2000 tweets:
- **Processing Time**: ~3 seconds
- **Storage Size**: 73 KB (compressed)
- **Memory Usage**: Efficient streaming
- **Scalability**: Supports 10x growth

## Future Enhancements

1. **Real-time Streaming**: Kafka integration
2. **Machine Learning**: BERT for sentiment
3. **Database**: Historical data storage
4. **API**: REST API for signal access
5. **Multi-platform**: Support other social platforms

## License

This project is created for Qode Technical Assignment.

## Author

Developed as part of technical evaluation process.

