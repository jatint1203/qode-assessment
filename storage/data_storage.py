"""
Data Storage Module
Implements efficient Parquet-based storage with compression
"""

import logging
from typing import List, Dict
import pandas as pd
import pyarrow.parquet as pq
from datetime import datetime
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataStorage:
    """Handles efficient data storage in Parquet format"""
    
    def __init__(self, storage_dir: str = 'storage'):
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
    
    def convert_to_dataframe(self, tweets: List[Dict]) -> pd.DataFrame:
        """Convert tweet list to pandas DataFrame"""
        logger.info(f"Converting {len(tweets)} tweets to DataFrame")
        
        records = []
        
        for tweet in tweets:
            record = {
                'tweet_id': tweet.get('tweet_id', ''),
                'username': tweet.get('username', ''),
                'content': tweet.get('content', ''),
                'timestamp': tweet.get('timestamp', ''),
                'hashtag': tweet.get('hashtag', ''),
                'scraped_at': tweet.get('scraped_at', datetime.now().isoformat()),
                'mentions': str(tweet.get('mentions', [])),
                'hashtags_in_tweet': str(tweet.get('hashtags_in_tweet', [])),
                'likes': tweet.get('engagement_metrics', {}).get('likes', 0),
                'retweets': tweet.get('engagement_metrics', {}).get('retweets', 0),
                'replies': tweet.get('engagement_metrics', {}).get('replies', 0),
                'views': tweet.get('engagement_metrics', {}).get('views', 0),
            }
            
            # Calculate total engagement
            record['total_engagement'] = (
                record['likes'] + record['retweets'] + record['replies']
            )
            
            records.append(record)
        
        df = pd.DataFrame(records)
        logger.info(f"Created DataFrame with shape {df.shape}")
        return df
    
    def save_to_parquet(self, tweets: List[Dict], filename: str = None) -> str:
        """Save tweets to Parquet file with compression"""
        if filename is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'tweets_{timestamp}.parquet'
        
        filepath = os.path.join(self.storage_dir, filename)
        
        # Convert to DataFrame
        df = self.convert_to_dataframe(tweets)
        
        # Save with compression for efficiency
        df.to_parquet(
            filepath,
            compression='snappy',
            index=False,
            engine='pyarrow'
        )
        
        logger.info(f"Saved {len(tweets)} tweets to {filepath}")
        return filepath
    
    def load_from_parquet(self, filename: str) -> pd.DataFrame:
        """Load tweets from Parquet file"""
        filepath = os.path.join(self.storage_dir, filename)
        
        if not os.path.exists(filepath):
            logger.error(f"File not found: {filepath}")
            return pd.DataFrame()
        
        df = pd.read_parquet(filepath)
        logger.info(f"Loaded {len(df)} tweets from {filepath}")
        return df
    
    def get_all_parquet_files(self) -> List[str]:
        """Get list of all Parquet files in storage directory"""
        parquet_files = [
            f for f in os.listdir(self.storage_dir)
            if f.endswith('.parquet')
        ]
        return sorted(parquet_files)
    
    def merge_parquet_files(self, output_filename: str = 'merged_tweets.parquet') -> str:
        """Merge all Parquet files into one"""
        files = self.get_all_parquet_files()
        
        if not files:
            logger.warning("No Parquet files found to merge")
            return None
        
        logger.info(f"Merging {len(files)} Parquet files")
        
        dataframes = []
        for file in files:
            df = self.load_from_parquet(file)
            dataframes.append(df)
        
        merged_df = pd.concat(dataframes, ignore_index=True)
        
        # Remove duplicates
        merged_df = merged_df.drop_duplicates(subset=['tweet_id'])
        
        output_path = os.path.join(self.storage_dir, output_filename)
        merged_df.to_parquet(
            output_path,
            compression='snappy',
            index=False,
            engine='pyarrow'
        )
        
        logger.info(f"Merged {len(merged_df)} unique tweets into {output_path}")
        return output_path


if __name__ == "__main__":
    storage = DataStorage()
    # Test with sample data
    sample_tweets = [
        {
            'tweet_id': '1',
            'username': 'user1',
            'content': 'Test tweet #nifty50',
            'timestamp': '2024-01-01T00:00:00Z',
            'hashtag': '#nifty50',
            'engagement_metrics': {'likes': 10, 'retweets': 5}
        }
    ]
    storage.save_to_parquet(sample_tweets)

