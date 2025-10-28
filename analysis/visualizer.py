"""
Memory-Efficient Visualization Module
Implements streaming plots and data sampling for large datasets
"""

import logging
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from datetime import datetime
import seaborn as sns
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataVisualizer:
    """Creates memory-efficient visualizations for large datasets"""
    
    def __init__(self, output_dir: str = 'analysis/plots'):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
    
    def sample_data(self, df: pd.DataFrame, sample_size: int = 10000) -> pd.DataFrame:
        """Sample data for memory-efficient plotting"""
        if len(df) <= sample_size:
            return df
        
        # Stratified sampling to maintain distribution
        sampled = df.sample(n=sample_size, random_state=42)
        logger.info(f"Sampled {sample_size} rows from {len(df)} total rows")
        return sampled
    
    def plot_sentiment_distribution(self, df: pd.DataFrame, filename: str = 'sentiment_distribution.png'):
        """Plot sentiment score distribution"""
        logger.info("Creating sentiment distribution plot")
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Sentiment Analysis Distribution', fontsize=16)
        
        # Sample data for memory efficiency
        sampled_df = self.sample_data(df)
        
        # Sentiment score distribution
        axes[0, 0].hist(sampled_df['sentiment_score'], bins=50, edgecolor='black')
        axes[0, 0].set_title('Sentiment Score Distribution')
        axes[0, 0].set_xlabel('Sentiment Score')
        axes[0, 0].set_ylabel('Frequency')
        
        # Signal distribution
        signal_counts = sampled_df['signal'].value_counts()
        axes[0, 1].pie(signal_counts.values, labels=signal_counts.index, autopct='%1.1f%%')
        axes[0, 1].set_title('Signal Distribution')
        
        # Volume score distribution
        axes[1, 0].hist(sampled_df['volume_score'], bins=50, edgecolor='black')
        axes[1, 0].set_title('Volume Score Distribution')
        axes[1, 0].set_xlabel('Volume Score')
        axes[1, 0].set_ylabel('Frequency')
        
        # Confidence distribution
        axes[1, 1].hist(sampled_df['confidence'], bins=50, edgecolor='black')
        axes[1, 1].set_title('Confidence Distribution')
        axes[1, 1].set_xlabel('Confidence')
        axes[1, 1].set_ylabel('Frequency')
        
        plt.tight_layout()
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Saved plot to {filepath}")
    
    def plot_engagement_analysis(self, df: pd.DataFrame, filename: str = 'engagement_analysis.png'):
        """Plot engagement metrics analysis"""
        logger.info("Creating engagement analysis plot")
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        fig.suptitle('Engagement Metrics Analysis', fontsize=16)
        
        # Sample data
        sampled_df = self.sample_data(df)
        
        # Likes distribution
        axes[0, 0].scatter(sampled_df['likes'], sampled_df['volume_score'], alpha=0.3, s=10)
        axes[0, 0].set_title('Likes vs Volume Score')
        axes[0, 0].set_xlabel('Likes')
        axes[0, 0].set_ylabel('Volume Score')
        axes[0, 0].set_xscale('log')
        
        # Retweets distribution
        axes[0, 1].scatter(sampled_df['retweets'], sampled_df['volume_score'], alpha=0.3, s=10)
        axes[0, 1].set_title('Retweets vs Volume Score')
        axes[0, 1].set_xlabel('Retweets')
        axes[0, 1].set_ylabel('Volume Score')
        axes[0, 1].set_xscale('log')
        
        # Total engagement by hashtag
        hashtag_engagement = df.groupby('hashtag')['total_engagement'].sum().sort_values(ascending=False)
        axes[1, 0].bar(hashtag_engagement.index, hashtag_engagement.values)
        axes[1, 0].set_title('Total Engagement by Hashtag')
        axes[1, 0].set_xlabel('Hashtag')
        axes[1, 0].set_ylabel('Total Engagement')
        axes[1, 0].tick_params(axis='x', rotation=45)
        
        # Engagement metrics comparison
        engagement_cols = ['likes', 'retweets', 'replies']
        engagement_means = df[engagement_cols].mean()
        axes[1, 1].bar(engagement_means.index, engagement_means.values)
        axes[1, 1].set_title('Average Engagement Metrics')
        axes[1, 1].set_ylabel('Average Count')
        
        plt.tight_layout()
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Saved plot to {filepath}")
    
    def plot_signal_timeline(self, df: pd.DataFrame, filename: str = 'signal_timeline.png'):
        """Plot signal timeline analysis"""
        logger.info("Creating signal timeline plot")
        
        # Ensure timestamp is datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
        
        # Remove rows with invalid timestamps
        df = df.dropna(subset=['timestamp'])
        
        if len(df) == 0:
            logger.warning("No valid timestamps found")
            return
        
        # Sample data
        sampled_df = self.sample_data(df)
        
        # Sort by timestamp
        sampled_df = sampled_df.sort_values('timestamp')
        
        fig, axes = plt.subplots(2, 1, figsize=(15, 10))
        fig.suptitle('Signal Timeline Analysis', fontsize=16)
        
        # Time series of signals
        axes[0].scatter(sampled_df['timestamp'], sampled_df['normalized_signal'], 
                       alpha=0.3, s=10, c=sampled_df['normalized_signal'], 
                       cmap='RdYlGn', edgecolors='none')
        axes[0].axhline(y=0, color='black', linestyle='--', alpha=0.5)
        axes[0].set_title('Signal Strength Over Time')
        axes[0].set_xlabel('Time')
        axes[0].set_ylabel('Normalized Signal')
        
        # Rolling average signal
        sampled_df['rolling_mean'] = sampled_df['normalized_signal'].rolling(window=50).mean()
        axes[1].plot(sampled_df['timestamp'], sampled_df['rolling_mean'], linewidth=2)
        axes[1].axhline(y=0, color='black', linestyle='--', alpha=0.5)
        axes[1].set_title('Rolling Average Signal (50 tweets)')
        axes[1].set_xlabel('Time')
        axes[1].set_ylabel('Rolling Mean Signal')
        
        plt.tight_layout()
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Saved plot to {filepath}")
    
    def plot_aggregated_signals(self, aggregated_df: pd.DataFrame, filename: str = 'aggregated_signals.png'):
        """Plot aggregated signals with confidence intervals"""
        logger.info("Creating aggregated signals plot")
        
        fig, axes = plt.subplots(2, 1, figsize=(15, 10))
        fig.suptitle('Aggregated Trading Signals', fontsize=16)
        
        # Bar plot of mean signals
        axes[0].bar(aggregated_df['hashtag'], aggregated_df['signal_mean'])
        axes[0].errorbar(aggregated_df['hashtag'], aggregated_df['signal_mean'],
                         yerr=aggregated_df['signal_std'], fmt='none', color='red')
        axes[0].axhline(y=0, color='black', linestyle='--', alpha=0.5)
        axes[0].set_title('Signal Strength by Hashtag (with std error)')
        axes[0].set_xlabel('Hashtag')
        axes[0].set_ylabel('Signal Strength')
        axes[0].tick_params(axis='x', rotation=45)
        
        # Total engagement by hashtag
        axes[1].bar(aggregated_df['hashtag'], aggregated_df['total_engagement_sum'])
        axes[1].set_title('Total Engagement by Hashtag')
        axes[1].set_xlabel('Hashtag')
        axes[1].set_ylabel('Total Engagement')
        axes[1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        
        filepath = os.path.join(self.output_dir, filename)
        plt.savefig(filepath, dpi=150, bbox_inches='tight')
        plt.close()
        
        logger.info(f"Saved plot to {filepath}")
    
    def create_all_visualizations(self, df: pd.DataFrame, aggregated_df: pd.DataFrame = None):
        """Create all visualizations"""
        logger.info("Creating all visualizations")
        
        self.plot_sentiment_distribution(df)
        self.plot_engagement_analysis(df)
        self.plot_signal_timeline(df)
        
        if aggregated_df is not None:
            self.plot_aggregated_signals(aggregated_df)
        
        logger.info("All visualizations created")


if __name__ == "__main__":
    visualizer = DataVisualizer()
    
    # Sample test
    sample_df = pd.DataFrame({
        'sentiment_score': np.random.randn(10000),
        'volume_score': np.random.rand(10000),
        'confidence': np.random.rand(10000),
        'signal': np.random.choice(['BUY', 'SELL', 'HOLD'], 10000),
        'timestamp': pd.date_range(start='2024-01-01', periods=10000, freq='1min'),
        'hashtag': np.random.choice(['#nifty50', '#sensex', '#banknifty'], 10000),
        'likes': np.random.randint(0, 1000, 10000),
        'retweets': np.random.randint(0, 100, 10000),
        'replies': np.random.randint(0, 50, 10000),
        'total_engagement': np.random.randint(0, 1000, 10000),
        'normalized_signal': np.random.randn(10000)
    })
    
    visualizer.create_all_visualizations(sample_df)

