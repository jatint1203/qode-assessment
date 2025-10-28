"""
Data Cleaning and Normalization Module
Handles Unicode, special characters, and data deduplication
"""

import re
import logging
from typing import List, Dict, Set
from datetime import datetime
import unicodedata

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataCleaner:
    """Cleans and normalizes scraped tweet data"""
    
    def __init__(self):
        self.seen_tweet_ids: Set[str] = set()
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text content"""
        if not text:
            return ""
        
        # Normalize Unicode characters
        text = unicodedata.normalize('NFKD', text)
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters but keep important ones for Indian content
        text = re.sub(r'[^\w\s@#.\-]', '', text)
        
        return text.strip()
    
    def parse_engagement_count(self, count_str: str) -> int:
        """Parse engagement count from string format"""
        if not count_str or not isinstance(count_str, str):
            return 0
        
        count_str = count_str.strip().lower()
        
        # Handle K, M suffixes
        multipliers = {
            'k': 1000,
            'm': 1000000
        }
        
        for suffix, multiplier in multipliers.items():
            if suffix in count_str:
                try:
                    number = float(count_str.replace(suffix, ''))
                    return int(number * multiplier)
                except:
                    return 0
        
        try:
            return int(count_str)
        except:
            return 0
    
    def normalize_tweet(self, tweet: Dict) -> Dict:
        """Normalize a single tweet"""
        cleaned_tweet = {
            'tweet_id': tweet.get('tweet_id', ''),
            'username': self.clean_text(tweet.get('username', '')),
            'content': self.clean_text(tweet.get('content', '')),
            'timestamp': tweet.get('timestamp', ''),
            'hashtag': tweet.get('hashtag', ''),
            'scraped_at': tweet.get('scraped_at', datetime.now().isoformat()),
            'mentions': tweet.get('mentions', []),
            'hashtags_in_tweet': tweet.get('hashtags_in_tweet', []),
            'engagement_metrics': {}
        }
        
        # Normalize engagement metrics
        metrics = tweet.get('engagement_metrics', {})
        for metric_name, metric_value in metrics.items():
            cleaned_tweet['engagement_metrics'][metric_name] = self.parse_engagement_count(metric_value)
        
        return cleaned_tweet
    
    def deduplicate_tweets(self, tweets: List[Dict]) -> List[Dict]:
        """Remove duplicate tweets based on tweet_id"""
        logger.info(f"Starting deduplication of {len(tweets)} tweets")
        
        unique_tweets = []
        seen_ids = set()
        
        for tweet in tweets:
            tweet_id = tweet.get('tweet_id')
            
            if tweet_id and tweet_id not in seen_ids:
                seen_ids.add(tweet_id)
                unique_tweets.append(tweet)
        
        logger.info(f"Deduplication complete: {len(unique_tweets)} unique tweets (removed {len(tweets) - len(unique_tweets)} duplicates)")
        return unique_tweets
    
    def clean_all(self, tweets: List[Dict]) -> List[Dict]:
        """Clean and normalize all tweets"""
        logger.info(f"Cleaning {len(tweets)} tweets")
        
        cleaned_tweets = []
        
        for tweet in tweets:
            cleaned = self.normalize_tweet(tweet)
            
            # Only keep tweets with essential data
            if cleaned['tweet_id'] and cleaned['content']:
                cleaned_tweets.append(cleaned)
        
        # Deduplicate
        cleaned_tweets = self.deduplicate_tweets(cleaned_tweets)
        
        logger.info(f"Cleaning complete: {len(cleaned_tweets)} valid tweets")
        return cleaned_tweets


if __name__ == "__main__":
    cleaner = DataCleaner()
    # Test with sample data
    sample_tweet = {
        'tweet_id': '123',
        'username': 'test_user',
        'content': '  Test   tweet  #nifty50  ',
        'timestamp': '2024-01-01T00:00:00Z',
        'hashtag': '#nifty50',
        'engagement_metrics': {'likes': '1.2K', 'retweets': '50'}
    }
    result = cleaner.normalize_tweet(sample_tweet)
    print(result)

