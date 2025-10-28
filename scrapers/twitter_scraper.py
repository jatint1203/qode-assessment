"""
Twitter Scraper Module for Indian Stock Market Intelligence
Implements Selenium-based scraping with anti-bot measures
"""

import time
import logging
import random
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import json
import re

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class TwitterScraper:
    """Scrapes Twitter/X for Indian stock market discussions"""
    
    def __init__(self, username=None, password=None):
        self.driver = None
        self.tweets_collected = []
        self.hashtags = ['#nifty50', '#sensex', '#intraday', '#banknifty']
        self.username = username or os.environ.get('TWITTER_USERNAME', '')
        self.password = password or os.environ.get('TWITTER_PASSWORD', '')
        self.logged_in = False
        
    def _init_driver(self) -> None:
        """Initialize Selenium WebDriver with anti-detection measures"""
        options = webdriver.ChromeOptions()
        
        # Anti-detection settings
        options.add_argument('--disable-blink-features=AutomationControlled')
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option('useAutomationExtension', False)
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-gpu')
        options.add_argument('--window-size=1920,1080')
        options.add_argument('user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        try:
            self.driver = webdriver.Chrome(options=options)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            logger.info("WebDriver initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize driver: {e}")
            raise
    
    def _human_like_delay(self, min_sec: float = 1.0, max_sec: float = 3.0) -> None:
        """Simulate human-like delays"""
        delay = random.uniform(min_sec, max_sec)
        logger.debug(f"Waiting {delay:.2f} seconds...")
        time.sleep(delay)
    
    def _scroll_page(self, num_scrolls: int = 3) -> None:
        """Scroll page with human-like behavior"""
        for _ in range(num_scrolls):
            # Random scroll amount
            scroll_amount = random.randint(300, 800)
            self.driver.execute_script(f"window.scrollBy(0, {scroll_amount});")
            self._human_like_delay(1.5, 3.0)  # Increased delay
    
    def login_to_twitter(self) -> bool:
        """Login to Twitter with credentials"""
        if self.logged_in:
            logger.info("Already logged in")
            return True
            
        try:
            logger.info("Attempting to login to Twitter...")
            
            # Navigate to Twitter login page
            logger.info("Navigating to login page...")
            self.driver.get("https://twitter.com/login")
            self._human_like_delay(5, 8)
            
            # Wait for page to load
            WebDriverWait(self.driver, 15).until(
                lambda driver: driver.execute_script("return document.readyState") == "complete"
            )
            logger.info("Page loaded, looking for username field...")
            
            # Find username input - try multiple approaches
            try:
                logger.info("Searching for username field...")
                
                # First try explicit XPath wait
                username_input = None
                
                # Wait a bit for JavaScript to render
                self._human_like_delay(2, 3)
                
                # Try to find username input with multiple selectors
                username_selectors = [
                    (By.XPATH, "//input[@autocomplete='username']"),
                    (By.XPATH, "//input[@name='text']"),
                    (By.XPATH, "//input[@type='text' and contains(@placeholder, 'Phone')]"),
                    (By.XPATH, "//input[@type='text' and contains(@placeholder, 'username')]"),
                    (By.CSS_SELECTOR, "input[autocomplete='username']"),
                    (By.CSS_SELECTOR, "input[name='text']"),
                ]
                
                for selector_type, selector in username_selectors:
                    try:
                        username_input = WebDriverWait(self.driver, 10).until(
                            EC.visibility_of_element_located((selector_type, selector))
                        )
                        logger.info(f"Found username input using: {selector}")
                        break
                    except:
                        continue
                
                if not username_input:
                    # Last resort: find all inputs and pick the first text input
                    logger.info("Trying to find username input as last resort...")
                    all_inputs = self.driver.find_elements(By.TAG_NAME, "input")
                    for inp in all_inputs:
                        inp_type = inp.get_attribute('type')
                        if inp_type in ['text', None] and inp.is_displayed():
                            username_input = inp
                            logger.info("Found username input by scanning all inputs")
                            break
                
                if not username_input:
                    raise Exception("Could not find username input after all strategies")
                
                # Type username with human-like delay
                logger.info("Entering username...")
                username_input.clear()
                for char in self.username:
                    username_input.send_keys(char)
                    time.sleep(random.uniform(0.05, 0.15))
                
                self._human_like_delay(2, 4)
                
                # Click Next button
                try:
                    next_buttons = [
                        "//span[text()='Next']",
                        "//div[@role='button'][contains(., 'Next')]",
                        "//button[contains(., 'Next')]"
                    ]
                    for xpath in next_buttons:
                        try:
                            next_btn = self.driver.find_element(By.XPATH, xpath)
                            next_btn.click()
                            break
                        except:
                            continue
                except:
                    # Try pressing Enter as fallback
                    username_input.send_keys(Keys.RETURN)
                
                self._human_like_delay(3, 5)
                
            except Exception as e:
                logger.error(f"Error entering username: {e}")
                return False
            
            # Enter password
            try:
                logger.info("Waiting for password field to appear...")
                # Wait for password input to appear
                self._human_like_delay(3, 5)
                
                # Try to find password input with multiple strategies
                password_input = None
                
                # Strategy 1: Wait for password field with WebDriverWait
                try:
                    password_input = WebDriverWait(self.driver, 15).until(
                        EC.visibility_of_element_located((By.XPATH, "//input[@type='password']"))
                    )
                    logger.info("Found password input by visibility wait")
                except:
                    logger.info("Strategy 1 failed, trying others...")
                    pass
                
                # Strategy 2: Try to find all inputs and filter for password type
                if not password_input:
                    try:
                        logger.info("Searching for password input by scanning all inputs...")
                        all_inputs = self.driver.find_elements(By.TAG_NAME, "input")
                        logger.info(f"Found {len(all_inputs)} total input elements")
                        for inp in all_inputs:
                            try:
                                inp_type = inp.get_attribute('type')
                                if inp_type == 'password' and inp.is_displayed():
                                    password_input = inp
                                    logger.info("Found password input by type and visibility")
                                    break
                            except:
                                continue
                    except Exception as e:
                        logger.info(f"Strategy 2 error: {e}")
                        pass
                
                # Strategy 3: Try XPath variations
                if not password_input:
                    password_xpaths = [
                        "//input[@autocomplete='current-password']",
                        "//input[@name='password']",
                        "//input[@type='password']",
                        "//input[@name='password'][@type='password']"
                    ]
                    for xpath in password_xpaths:
                        try:
                            logger.info(f"Trying XPath: {xpath}")
                            password_input = WebDriverWait(self.driver, 5).until(
                                EC.visibility_of_element_located((By.XPATH, xpath))
                            )
                            logger.info(f"Found password input with XPath: {xpath}")
                            break
                        except:
                            continue
                
                if not password_input:
                    # Log debugging info
                    logger.error("Could not find password input")
                    logger.error(f"Current URL: {self.driver.current_url}")
                    logger.error(f"Page title: {self.driver.title}")
                    
                    # Try to get all inputs on page for debugging
                    try:
                        all_inputs = self.driver.find_elements(By.TAG_NAME, "input")
                        logger.error(f"Found {len(all_inputs)} input elements:")
                        for i, inp in enumerate(all_inputs):
                            logger.error(f"Input {i}: type={inp.get_attribute('type')}, name={inp.get_attribute('name')}, visible={inp.is_displayed()}")
                    except:
                        pass
                    
                    raise Exception("Could not find password input after all strategies")
                
                logger.info("Entering password...")
                password_input.clear()
                self._human_like_delay(0.5, 1.0)
                
                # Type password character by character (like a human)
                for char in self.password:
                    password_input.send_keys(char)
                    time.sleep(random.uniform(0.05, 0.15))
                
                self._human_like_delay(2, 4)
                
                # Click Log in button
                try:
                    login_buttons = [
                        "//span[text()='Log in']",
                        "//div[@role='button'][contains(., 'Log in')]",
                        "//button[contains(., 'Log in')]",
                        "//span[text()='Sign in']",
                        "//button[@type='submit']"
                    ]
                    
                    login_btn = None
                    for xpath in login_buttons:
                        try:
                            login_btn = self.driver.find_element(By.XPATH, xpath)
                            logger.info(f"Found login button with: {xpath}")
                            break
                        except:
                            continue
                    
                    if login_btn:
                        login_btn.click()
                        logger.info("Clicked login button")
                    else:
                        # Try pressing Enter as fallback
                        logger.info("Trying Enter key as fallback")
                        password_input.send_keys(Keys.RETURN)
                except Exception as e:
                    logger.warning(f"Could not find login button: {e}. Trying Enter key.")
                    password_input.send_keys(Keys.RETURN)
                
                self._human_like_delay(5, 8)  # Wait for login to complete
                
                # Check if logged in successfully
                current_url = self.driver.current_url
                logger.info(f"Current URL after login: {current_url}")
                
                if "home" in current_url.lower() or "twitter.com/home" in current_url:
                    self.logged_in = True
                    logger.info("Successfully logged in to Twitter")
                    return True
                elif "login" not in current_url.lower() and "signin" not in current_url.lower():
                    # Not on login page, assume successful
                    self.logged_in = True
                    logger.info("Assuming login successful - not on login page")
                    return True
                else:
                    logger.warning(f"Login status unclear. Current URL: {current_url}")
                    return False
                    
            except Exception as e:
                logger.error(f"Error entering password: {e}")
                import traceback
                logger.error(traceback.format_exc())
                return False
                
        except Exception as e:
            logger.error(f"Login failed: {e}")
            return False
    
    def _scrape_tweet_element(self, element, hashtag: str) -> Optional[Dict]:
        """Extract tweet data from a tweet element"""
        try:
            tweet_data = {
                'hashtag': hashtag,
                'scraped_at': datetime.now().isoformat(),
                'username': None,
                'timestamp': None,
                'content': None,
                'engagement_metrics': {},
                'mentions': [],
                'hashtags_in_tweet': [],
                'tweet_id': None
            }
            
            # Extract username
            try:
                username_elem = element.find_element(By.XPATH, ".//div[@data-testid='User-Name']//a")
                username = username_elem.get_attribute('href').split('/')[-1]
                tweet_data['username'] = username
            except:
                pass
            
            # Extract tweet content
            try:
                # Try different selectors for tweet content
                text_selectors = [
                    "//div[@data-testid='tweetText']",
                    "//div[contains(@class, 'TweetTextSize')]",
                    ".//span[contains(@class, 'TweetTextSize')]"
                ]
                
                for selector in text_selectors:
                    try:
                        if selector.startswith("//"):
                            content_elem = element.find_element(By.XPATH, selector)
                        else:
                            content_elem = element.find_element(By.XPATH, selector)
                        tweet_data['content'] = content_elem.text
                        break
                    except:
                        continue
            except:
                pass
            
            # Extract timestamp
            try:
                time_elem = element.find_element(By.XPATH, ".//time")
                tweet_data['timestamp'] = time_elem.get_attribute('datetime')
                tweet_data['tweet_id'] = time_elem.get_attribute('href').split('/')[-1] if time_elem.get_attribute('href') else None
            except:
                pass
            
            # Extract engagement metrics
            try:
                metrics = element.find_elements(By.XPATH, ".//button[@data-testid]")
                for metric in metrics:
                    metric_type = metric.get_attribute('data-testid')
                    try:
                        count_elem = metric.find_element(By.XPATH, ".//span[contains(@class, 'Text')]")
                        count = count_elem.text
                        if 'reply' in metric_type:
                            tweet_data['engagement_metrics']['replies'] = count
                        elif 'retweet' in metric_type:
                            tweet_data['engagement_metrics']['retweets'] = count
                        elif 'like' in metric_type:
                            tweet_data['engagement_metrics']['likes'] = count
                        elif 'view' in metric_type or 'analytics' in metric_type:
                            tweet_data['engagement_metrics']['views'] = count
                    except:
                        pass
            except:
                pass
            
            # Extract mentions and hashtags from content
            if tweet_data['content']:
                mentions = re.findall(r'@(\w+)', tweet_data['content'])
                tweet_data['mentions'] = list(set(mentions))
                
                hashtags = re.findall(r'#(\w+)', tweet_data['content'])
                tweet_data['hashtags_in_tweet'] = list(set(hashtags))
            
            return tweet_data if tweet_data['content'] else None
            
        except Exception as e:
            logger.debug(f"Error extracting tweet data: {e}")
            return None
    
    def search_and_scrape(self, hashtag: str, target_count: int = 500) -> List[Dict]:
        """Search for tweets with specific hashtag and scrape them"""
        logger.info(f"Starting search for {hashtag}")
        
        tweets = []
        max_scrolls = 50  # Prevent infinite scrolling
        scroll_count = 0
        
        try:
            # Construct search URL
            search_query = f"https://twitter.com/search?q=%23{hashtag.replace('#', '')}&f=live"
            
            logger.info(f"Navigating to: {search_query}")
            self.driver.get(search_query)
            self._human_like_delay(5, 8)  # Longer delay
            
            # Check if login is required and perform login if needed
            if "login" in self.driver.current_url.lower() or not self.logged_in:
                logger.info("Login required. Attempting to login...")
                if not self.login_to_twitter():
                    logger.error("Could not login. Twitter requires authentication.")
                    return tweets
                
                # Navigate to search page again after login
                logger.info("Navigating to search page after login...")
                self.driver.get(search_query)
                self._human_like_delay(5, 8)
            
            # Wait for tweets to load
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//article[@data-testid='tweet']"))
                )
                logger.info("Tweets loaded successfully")
            except TimeoutException:
                logger.warning("No tweets found or timeout waiting for tweets")
                return tweets
            
            seen_tweet_ids = set()
            
            while len(tweets) < target_count and scroll_count < max_scrolls:
                try:
                    # Find all tweet elements
                    tweet_elements = self.driver.find_elements(By.XPATH, "//article[@data-testid='tweet']")
                    
                    logger.info(f"Found {len(tweet_elements)} tweet elements on current view")
                    
                    for element in tweet_elements:
                        if len(tweets) >= target_count:
                            break
                        
                        tweet_data = self._scrape_tweet_element(element, hashtag)
                        
                        if tweet_data and tweet_data['tweet_id']:
                            if tweet_data['tweet_id'] not in seen_tweet_ids:
                                seen_tweet_ids.add(tweet_data['tweet_id'])
                                tweets.append(tweet_data)
                                logger.debug(f"Collected tweet {len(tweets)}: {tweet_data['tweet_id']}")
                    
                    # Scroll to load more tweets
                    self._scroll_page(2)
                    scroll_count += 1
                    
                    logger.info(f"Progress: {len(tweets)}/{target_count} tweets collected")
                    
                    # Random delay between scrolls (increased)
                    self._human_like_delay(3, 6)
                    
                except Exception as e:
                    logger.error(f"Error during scrolling: {e}")
                    break
            
            logger.info(f"Finished scraping {hashtag}: {len(tweets)} tweets collected")
            return tweets
            
        except Exception as e:
            logger.error(f"Error in search_and_scrape: {e}")
            return tweets
    
    def collect_all_hashtags(self, tweets_per_hashtag: int = 500) -> List[Dict]:
        """Collect tweets for all target hashtags"""
        all_tweets = []
        
        for hashtag in self.hashtags:
            try:
                tweets = self.search_and_scrape(hashtag, tweets_per_hashtag)
                all_tweets.extend(tweets)
                self.tweets_collected.extend(tweets)
                
                # Delay between hashtag searches (increased for safety)
                self._human_like_delay(10, 20)
                
                # Save progress
                self._save_progress(all_tweets)
                
            except Exception as e:
                logger.error(f"Error collecting {hashtag}: {e}")
                continue
        
        return all_tweets
    
    def _save_progress(self, tweets: List[Dict]) -> None:
        """Save scraped tweets to JSON file"""
        try:
            with open('storage/scraped_tweets.json', 'w') as f:
                json.dump(tweets, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved progress: {len(tweets)} tweets")
        except Exception as e:
            logger.error(f"Error saving progress: {e}")
    
    def close(self) -> None:
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            logger.info("WebDriver closed")


if __name__ == "__main__":
    scraper = TwitterScraper()
    try:
        scraper._init_driver()
        tweets = scraper.collect_all_hashtags(tweets_per_hashtag=500)
        print(f"Total tweets collected: {len(tweets)}")
    finally:
        scraper.close()
