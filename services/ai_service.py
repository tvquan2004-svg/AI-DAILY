import os
import logging
from groq import Groq
import config

logger = logging.getLogger(__name__)

def generate_briefing(emails, github_repos, news_items):
    """
    Generates a daily morning briefing using Groq API.
    """
    if not config.GROQ_API_KEY:
        logger.warning("GROQ_API_KEY is not set. Cannot generate AI briefing.")
        return None
        
    try:
        # Load the prompt template
        current_dir = os.path.dirname(os.path.abspath(__file__))
        prompt_path = os.path.join(current_dir, "..", "prompts", "briefing_prompt.txt")
        
        with open(prompt_path, "r", encoding="utf-8") as f:
            prompt_template = f.read()
            
        # Format the inputs into textual representations
        formatted_emails = ""
        if emails:
            for idx, email in enumerate(emails, 1):
                formatted_emails += (
                    f"{idx}. From: {email['sender']}\n"
                    f"   Subject: {email['subject']}\n"
                    f"   Date: {email['date']}\n"
                    f"   Snippet: {email['snippet']}\n"
                    f"   Body: {email['body']}\n\n"
                )
        else:
            formatted_emails = "No unread emails."
            
        formatted_github = ""
        if github_repos:
            for idx, repo in enumerate(github_repos, 1):
                formatted_github += (
                    f"{idx}. {repo['name']} (Stars: {repo['stars']}, Lang: {repo['language']})\n"
                    f"   URL: {repo['url']}\n"
                    f"   Category: {repo['category']}\n"
                    f"   Description: {repo['description']}\n\n"
                )
        else:
            formatted_github = "No trending repositories fetched."
            
        formatted_news = ""
        if news_items:
            for idx, news in enumerate(news_items[:config.MAX_NEWS_ITEMS], 1):
                formatted_news += (
                    f"{idx}. Title: {news['title']}\n"
                    f"   Source: {news['source']}\n"
                    f"   Link: {news['link']}\n"
                    f"   Summary: {news['summary']}\n\n"
                )
        else:
            formatted_news = "No new news items parsed."
            
        # Populate the template
        prompt = prompt_template.format(
            emails=formatted_emails,
            github_repos=formatted_github,
            news_items=formatted_news
        )
        
        # Initialize Groq client
        client = Groq(api_key=config.GROQ_API_KEY)
        
        logger.info(f"Sending request to Groq using model: {config.GROQ_MODEL}")
        
        response = client.chat.completions.create(
            model=config.GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You are a helpful and precise personal assistant formatting a daily briefing email in Vietnamese. Always respond using standard HTML tags (such as <b>, <i>, <code>, <a> for links). Do not wrap code in markdown backticks in your output; return direct text. Trả lời bằng tiếng Việt."
                },
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=2048
        )
        
        briefing = response.choices[0].message.content
        logger.info("Successfully generated AI briefing.")
        return briefing
        
    except Exception as e:
        logger.error(f"Error generating AI briefing: {e}")
        return None
