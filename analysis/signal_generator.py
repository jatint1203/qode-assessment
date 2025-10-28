"""
Signal Generation Module
Converts textual data into quantitative trading signals
"""

import logging
from typing import List, Dict, Tuple
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SignalGenerator:
    """Generates trading signals from tweet data"""
    
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=100,
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.bullish_keywords = ['buy', 'bull', 'bullish', 'uptrend', 'rally', 'gain', 'profit', 'win', 'long']
        self.bearish_keywords = ['sell', 'bear', 'bearish', 'downtrend', 'crash', 'loss', 'short', 'fall']
        self.neutral_keywords = ['hold', 'wait', 'watch', 'stable', 'neutral']
    
    def calculate_sentiment_score(self, text: str) -> float:
        """Calculate sentiment score from text"""
        if not text:
            return 0.0
        
        text_lower = text.lower()
        
        bullish_count = sum(1 for word in self.bullish_keywords if word in text_lower)
        bearish_count = sum(1 for word in self.bearish_keywords if word in text_lower)
        neutral_count = sum(1 for word in self.neutral_keywords if word in text_lower)
        
        total = bullish_count + bearish_count
        
        if total == 0:
            return 0.5  # Neutral
        
        score = (bullish_count - bearish_count) / total
        return score
    
    def calculate_volume_score(self, likes: int, retweets: int, replies: int, views: int = 0) -> float:
        """Calculate volume/engagement score"""
        total_engagement = likes + retweets + replies
        
        # Normalize using log scale
        if total_engagement <= 0:
            return 0.0
        
        normalized = np.log1p(total_engagement) / 10.0  # Max around 1
        return min(normalized, 1.0)
    
    def generate_text_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate TF-IDF features from tweet content"""
        logger.info("Generating text features")
        
        texts = df['content'].fillna('').tolist()
        
        try:
            tfidf_matrix = self.vectorizer.fit_transform(texts)
            
            # Get feature names
            feature_names = self.vectorizer.get_feature_names_out()
            
            # Convert to DataFrame
            tfidf_df = pd.DataFrame(
                tfidf_matrix.toarray(),
                columns=[f'tfidf_{name}' for name in feature_names],
                index=df.index
            )
            
            return tfidf_df
        except Exception as e:
            logger.error(f"Error generating text features: {e}")
            return pd.DataFrame()
    
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Generate composite trading signals"""
        logger.info(f"Generating signals for {len(df)} tweets")
        
        df = df.copy()
        
        # Calculate sentiment scores
        df['sentiment_score'] = df['content'].apply(self.calculate_sentiment_score)
        
        # Calculate volume scores
        df['volume_score'] = df.apply(
            lambda row: self.calculate_volume_score(
                row.get('likes', 0),
                row.get('retweets', 0),
                row.get('replies', 0),
                row.get('views', 0)
            ),
            axis=1
        )
        
        # Calculate engagement multiplier
        df['engagement_multiplier'] = 1 + df['volume_score']
        
        # Weighted signal = sentiment * engagement
        df['signal_strength'] = df['sentiment_score'] * df['engagement_multiplier']
        
        # Normalize to -1 to 1 range
        if df['signal_strength'].max() - df['signal_strength'].min() > 0:
            df['normalized_signal'] = (
                2 * (df['signal_strength'] - df['signal_strength'].min()) /
                (df['signal_strength'].max() - df['signal_strength'].min()) - 1
            )
        else:
            df['normalized_signal'] = df['signal_strength']
        
        # Calculate confidence based on engagement
        df['confidence'] = df['volume_score']
        
        # Binary signal (Buy/Sell/Hold)
        df['signal'] = df['normalized_signal'].apply(
            lambda x: 'BUY' if x > 0.3 else ('SELL' if x < -0.3 else 'HOLD')
        )
        
        logger.info("Signals generated successfully")
        return df
    
    def aggregate_signals(self, df: pd.DataFrame, group_by: str = 'hashtag') -> pd.DataFrame:
        """Aggregate signals by group with confidence intervals"""
        logger.info(f"Aggregating signals by {group_by}")
        
        aggregated = df.groupby(group_by).agg({
            'signal_strength': ['mean', 'std', 'count'],
            'volume_score': 'mean',
            'confidence': 'mean',
            'total_engagement': 'sum'
        }).reset_index()
        
        # Flatten column names
        aggregated.columns = [
            f"{col[0]}_{col[1]}" if col[1] else col[0]
            for col in aggregated.columns
        ]
        
        # Calculate confidence intervals (simplified)
        aggregated['signal_mean'] = aggregated['signal_strength_mean']
        aggregated['signal_std'] = aggregated['signal_strength_std']
        aggregated['confidence_lower'] = aggregated['signal_mean'] - aggregated['signal_std']
        aggregated['confidence_upper'] = aggregated['signal_mean'] + aggregated['signal_std']
        
        logger.info(f"Signal aggregation complete")
        return aggregated


if __name__ == "__main__":
    generator = SignalGenerator()
    
    # Test with sample data
    sample_df = pd.DataFrame({
        'content': ['Buy now! #nifty50', 'Sell stocks', 'Hold position'],
        'likes': [100, 50, 10],
        'retweets': [20, 5, 2],
        'replies': [10, 5, 1],
        'hashtag': ['#nifty50', '#sensex', '#nifty50']
    })
    
    df_with_signals = generator.generate_signals(sample_df)
    print(df_with_signals[['content', 'sentiment_score', 'volume_score', 'signal', 'confidence']])

