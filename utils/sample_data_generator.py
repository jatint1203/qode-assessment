"""
Sample Data Generator for Testing
Creates realistic sample data when live scraping is not available
"""

import json
import random
import re
from datetime import datetime, timedelta
from typing import List, Dict

def generate_sample_tweets(count: int = 2000) -> List[Dict]:
    """Generate sample tweets for testing"""
    
    hashtags = ['#nifty50', '#sensex', '#intraday', '#banknifty']
    
    users = [
        'market_analyst', 'stocks_guru', 'nifty_tracker', 'sensex_expert',
        'day_trader_123', 'equity_master', 'banknifty_pro', 'intraday_king',
        'market_wizard', 'stock_savvy', 'bullish_india', 'bear_market_alert'
    ]
    
    content_templates = [
        "{hashtag} looking bullish today! Strong support at {level}",
        "Bears taking over {hashtag}. Watch for support breakdown at {level}",
        "{hashtag} consolidating. Good time to wait and watch.",
        "Massive volume on {hashtag}! Expect volatility ahead.",
        "{hashtag} breakout imminent. Buy signal strong!",
        "Support holding well on {hashtag}. Bulls in control.",
        "{hashtag} resistance tested. Might see correction soon.",
        "Excellent entry point for {hashtag} at current levels.",
        "{hashtag} in downtrend. Consider short positions.",
        "Bullish momentum building on {hashtag}. Target {level}",
        "Watch {hashtag} carefully. Key decision point ahead.",
        "{hashtag} showing divergence. Possible reversal signal.",
        "High volume breakout on {hashtag}! Trend is your friend.",
        "{hashtag} forming bullish pattern. Entry confirmed.",
        "Caution: {hashtag} near resistance. Take profits.",
    ]
    
    mentions = users[:5]  # Some users mention others
    
    tweets = []
    
    for i in range(count):
        hashtag = random.choice(hashtags)
        username = random.choice(users)
        timestamp = (datetime.now() - timedelta(hours=random.randint(0, 24))).isoformat()
        
        # Generate content
        template = random.choice(content_templates)
        level = random.randint(18000, 22000)
        content = template.format(hashtag=hashtag, level=level)
        
        # Add mentions and hashtags randomly
        if random.random() < 0.3:
            mentioned_user = random.choice(mentions)
            content = f"@{mentioned_user} {content}"
        
        # Add extra hashtags
        if random.random() < 0.4:
            extra_hashtag = random.choice(hashtags)
            if extra_hashtag != hashtag:
                content = f"{content} {extra_hashtag}"
        
        # Generate engagement metrics
        likes = random.randint(0, 1000)
        retweets = random.randint(0, 200)
        replies = random.randint(0, 100)
        views = random.randint(100, 10000)
        
        tweet = {
            'tweet_id': f'sample_{i}_{random.randint(1000, 9999)}',
            'username': username,
            'content': content,
            'timestamp': timestamp,
            'hashtag': hashtag,
            'scraped_at': datetime.now().isoformat(),
            'mentions': list(set(re.findall(r'@(\w+)', content))) if '@' in content else [],
            'hashtags_in_tweet': list(set(re.findall(r'#(\w+)', content))),
            'engagement_metrics': {
                'likes': str(likes),
                'retweets': str(retweets),
                'replies': str(replies),
                'views': str(views)
            }
        }
        
        tweets.append(tweet)
    
    return tweets


def save_sample_data(filename: str = 'storage/sample_tweets.json'):
    """Generate and save sample data"""
    import os
    os.makedirs('storage', exist_ok=True)
    
    tweets = generate_sample_tweets(count=2000)
    
    with open(filename, 'w') as f:
        json.dump(tweets, f, indent=2)
    
    print(f"Generated {len(tweets)} sample tweets saved to {filename}")
    return tweets


if __name__ == "__main__":
    save_sample_data()