"""
Main Execution Script for Market Intelligence System
Orchestrates data collection, processing, analysis, and visualization
"""

import logging
import os
from datetime import datetime
import concurrent.futures
from typing import List, Dict
import pandas as pd
import json

from scrapers.twitter_scraper import TwitterScraper
from data_processors.cleaner import DataCleaner
from storage.data_storage import DataStorage
from analysis.signal_generator import SignalGenerator
from analysis.visualizer import DataVisualizer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/main.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class MarketIntelligenceSystem:
    """Main system orchestrator"""
    
    def __init__(self):
        self.scraper = TwitterScraper()
        self.cleaner = DataCleaner()
        self.storage = DataStorage()
        self.signal_generator = SignalGenerator()
        self.visualizer = DataVisualizer()
        
        # Create necessary directories
        os.makedirs('logs', exist_ok=True)
        os.makedirs('storage', exist_ok=True)
        os.makedirs('analysis/plots', exist_ok=True)
    
    def load_sample_data_if_needed(self) -> List[Dict]:
        """Load sample data if scraping fails or returns insufficient data"""
        from utils.sample_data_generator import save_sample_data
        
        logger.info("Generating sample data for demonstration...")
        tweets = save_sample_data('storage/scraped_tweets.json')
        return tweets
    
    def run_collection(self, tweets_per_hashtag: int = 500) -> List[Dict]:
        """Run data collection"""
        logger.info("Starting data collection")
        
        tweets = []
        
        try:
            self.scraper._init_driver()
            tweets = self.scraper.collect_all_hashtags(tweets_per_hashtag)
            
            logger.info(f"Collection complete: {len(tweets)} tweets collected")
            
        except Exception as e:
            logger.error(f"Error in data collection: {e}")
            logger.warning("Collection failed. Using sample data...")
            tweets = self.load_sample_data_if_needed()
        finally:
            if self.scraper.driver:
                self.scraper.close()
        
        return tweets
    
    def run_processing(self, tweets: List[Dict]) -> List[Dict]:
        """Process and clean data"""
        logger.info("Starting data processing")
        
        cleaned_tweets = self.cleaner.clean_all(tweets)
        
        # Save to Parquet
        self.storage.save_to_parquet(cleaned_tweets)
        
        logger.info(f"Processing complete: {len(cleaned_tweets)} tweets processed")
        return cleaned_tweets
    
    def run_analysis(self, tweets: List[Dict]) -> tuple:
        """Generate signals and aggregate"""
        logger.info("Starting signal generation")
        
        # Convert to DataFrame
        df = self.storage.convert_to_dataframe(tweets)
        
        if len(df) == 0:
            logger.error("No data to analyze")
            return df, pd.DataFrame()
        
        # Generate signals
        df_with_signals = self.signal_generator.generate_signals(df)
        
        # Aggregate signals
        aggregated_df = self.signal_generator.aggregate_signals(df_with_signals)
        
        # Save analysis results
        self.storage.save_to_parquet(
            df_with_signals.to_dict('records'),
            filename='tweets_with_signals.parquet'
        )
        
        logger.info("Analysis complete")
        return df_with_signals, aggregated_df
    
    def run_visualization(self, df, aggregated_df=None):
        """Create visualizations"""
        logger.info("Starting visualization")
        
        try:
            self.visualizer.create_all_visualizations(df, aggregated_df)
            logger.info("Visualization complete")
        except Exception as e:
            logger.error(f"Error in visualization: {e}")
    
    def run_full_pipeline(self):
        """Run complete pipeline"""
        logger.info("=" * 50)
        logger.info("Starting Market Intelligence System")
        logger.info("=" * 50)
        
        try:
            # 1. Collection
            tweets = self.run_collection(tweets_per_hashtag=500)
            
            if len(tweets) < 100:
                logger.warning(f"Only collected {len(tweets)} tweets. Using sample data if collection failed.")
            
            # 2. Processing
            cleaned_tweets = self.run_processing(tweets)
            
            # 3. Analysis
            df, aggregated_df = self.run_analysis(cleaned_tweets)
            
            # 4. Visualization
            self.run_visualization(df, aggregated_df)
            
            # 5. Generate summary report
            self.generate_summary_report(df, aggregated_df)
            
            logger.info("=" * 50)
            logger.info("Pipeline Complete!")
            logger.info("=" * 50)
            
        except Exception as e:
            logger.error(f"Error in pipeline: {e}")
            raise
    
    def generate_summary_report(self, df, aggregated_df=None):
        """Generate summary report"""
        logger.info("Generating summary report")
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_tweets': len(df),
            'unique_users': df['username'].nunique() if 'username' in df.columns else 0,
            'hashtags': df['hashtag'].value_counts().to_dict() if 'hashtag' in df.columns else {},
            'signal_distribution': df['signal'].value_counts().to_dict() if 'signal' in df.columns else {},
            'avg_sentiment': float(df['sentiment_score'].mean()) if 'sentiment_score' in df.columns else 0,
            'total_engagement': int(df['total_engagement'].sum()) if 'total_engagement' in df.columns else 0,
        }
        
        # Add aggregated data if available
        if aggregated_df is not None and len(aggregated_df) > 0:
            report['aggregated_signals'] = aggregated_df.to_dict('records')
        
        # Save report
        with open('analysis/summary_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        logger.info("Summary report saved to analysis/summary_report.json")
        
        # Print summary
        print("\n" + "=" * 50)
        print("SUMMARY REPORT")
        print("=" * 50)
        print(f"Total Tweets: {report['total_tweets']}")
        print(f"Unique Users: {report['unique_users']}")
        print(f"Average Sentiment: {report['avg_sentiment']:.2f}")
        print(f"Total Engagement: {report['total_engagement']}")
        if 'signal_distribution' in report:
            print("\nSignal Distribution:")
            for signal, count in report['signal_distribution'].items():
                print(f"  {signal}: {count}")
        print("=" * 50)


if __name__ == "__main__":
    # Create and run system
    system = MarketIntelligenceSystem()
    system.run_full_pipeline()