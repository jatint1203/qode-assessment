"""
Quick test of the Twitter scraper with login
"""
import logging
logging.basicConfig(level=logging.INFO)

from scrapers.twitter_scraper import TwitterScraper

# Test with just a few tweets
try:
    scraper = TwitterScraper()
    scraper._init_driver()
    
    print("\n=== Testing Login ===")
    logged_in = scraper.login_to_twitter()
    print(f"Login successful: {logged_in}")
    
    if logged_in:
        print("\n=== Testing Scrape (5 tweets only) ===")
        tweets = scraper.search_and_scrape('#nifty50', target_count=5)
        print(f"\nCollected {len(tweets)} tweets")
        if tweets:
            print("\nSample tweet:")
            print(f"  Content: {tweets[0].get('content', 'N/A')[:100]}")
            print(f"  Username: {tweets[0].get('username', 'N/A')}")
            print(f"  Engagement: {tweets[0].get('engagement_metrics', {})}")
    else:
        print("Login failed - cannot test scraping")
        
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
finally:
    if scraper.driver:
        scraper.close()
    print("\nTest complete!")


