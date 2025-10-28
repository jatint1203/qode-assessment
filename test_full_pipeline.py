"""
Test the full pipeline with sample data
"""
import os
import json
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/test.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

from data_processors.cleaner import DataCleaner
from storage.data_storage import DataStorage
from analysis.signal_generator import SignalGenerator
from analysis.visualizer import DataVisualizer
import pandas as pd

print("\n" + "="*50)
print("TESTING FULL PIPELINE WITH SAMPLE DATA")
print("="*50)

# Load sample data
print("\n1. Loading sample data...")
with open('storage/sample_tweets.json', 'r') as f:
    raw_tweets = json.load(f)
print(f"   Loaded {len(raw_tweets)} raw tweets")

# Clean data
print("\n2. Cleaning data...")
cleaner = DataCleaner()
cleaned_tweets = cleaner.clean_all(raw_tweets)
print(f"   {len(cleaned_tweets)} clean tweets")

# Store in Parquet
print("\n3. Storing in Parquet format...")
storage = DataStorage()
storage.save_to_parquet(cleaned_tweets, 'test_tweets.parquet')
print(f"   Saved to test_tweets.parquet")

# Generate signals
print("\n4. Generating trading signals...")
df = storage.convert_to_dataframe(cleaned_tweets)
signal_generator = SignalGenerator()
df_with_signals = signal_generator.generate_signals(df)
print(f"   Generated signals for {len(df_with_signals)} tweets")

# Aggregate
print("\n5. Aggregating signals...")
aggregated = signal_generator.aggregate_signals(df_with_signals)
print(f"   Aggregated by {len(aggregated)} hashtags")

# Visualize
print("\n6. Creating visualizations...")
visualizer = DataVisualizer(output_dir='analysis/plots')
visualizer.create_all_visualizations(df_with_signals, aggregated)
print("   Visualizations created")

# Summary
print("\n" + "="*50)
print("PIPELINE TEST SUMMARY")
print("="*50)
print(f"Total Tweets Processed: {len(cleaned_tweets)}")
print(f"Unique Users: {df['username'].nunique()}")
print(f"Average Sentiment: {df_with_signals['sentiment_score'].mean():.3f}")
print(f"Total Engagement: {df['total_engagement'].sum()}")
print(f"\nSignal Distribution:")
print(df_with_signals['signal'].value_counts())
print("\nHashtag Distribution:")
print(df['hashtag'].value_counts())

# Save signals
storage.save_to_parquet(df_with_signals.to_dict('records'), 'test_signals.parquet')
print("\n✅ All files saved successfully!")
print("\nGenerated files:")
print("  - storage/test_tweets.parquet")
print("  - storage/test_signals.parquet")
print("  - analysis/plots/*.png")
print("="*50)


