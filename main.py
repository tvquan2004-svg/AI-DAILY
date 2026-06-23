import argparse
import sys
import logging
import config
from services.gmail_service import fetch_unread_emails
from services.github_service import fetch_trending_repositories
from services.news_service import fetch_rss_news
from services.ai_service import generate_briefing
from services.email_service import send_email

# Setup logging to stdout for GitHub Actions logs visibility
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("ai_secretary")

def main():
    parser = argparse.ArgumentParser(description="AI Secretary Daily Briefing MVP")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Run the collectors and generate the AI briefing, but print to console instead of sending email."
    )
    args = parser.parse_args()

    logger.info("Starting AI Secretary Morning Briefing Pipeline...")

    try:
        # Validate critical secrets (skip validation only if dry-running without AI keys for testing)
        if not args.dry_run:
            config.validate_config()
    except ValueError as e:
        logger.error(f"Configuration validation failed: {e}")
        sys.exit(1)

    # 1. Fetch data from sources
    logger.info("Step 1: Collecting data from APIs and feeds...")
    
    # Gmail
    logger.info("Fetching unread emails...")
    emails = fetch_unread_emails()
    
    # GitHub Trending
    logger.info("Fetching trending GitHub repositories...")
    github_repos = fetch_trending_repositories()
    
    # RSS News
    logger.info("Fetching AI & IT News RSS feeds...")
    news_items = fetch_rss_news()
    
    # 2. Run through OpenAI Summarization Layer
    logger.info("Step 2: Sending data to Groq Summarization Layer...")
    briefing = generate_briefing(emails, github_repos, news_items)
    
    if not briefing:
        logger.error("Failed to generate briefing content.")
        sys.exit(1)
        
    # 3. Deliver briefing
    if args.dry_run:
        logger.info("Step 3 [DRY-RUN]: Printing generated briefing to console:\n")
        print("=" * 60)
        print(briefing)
        print("=" * 60)
    else:
        logger.info("Step 3: Sending briefing via Email...")
        success = send_email(briefing)
        if success:
            logger.info("AI Secretary Pipeline executed successfully!")
        else:
            logger.error("Failed to deliver briefing via Email.")
            sys.exit(1)

if __name__ == "__main__":
    main()
