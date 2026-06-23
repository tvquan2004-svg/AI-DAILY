import logging
from datetime import datetime, timedelta, timezone
import requests
import config

logger = logging.getLogger(__name__)

def fetch_trending_repositories():
    """
    Fetches trending repositories from GitHub.
    Combines:
    1. Top starred repositories overall created in the last 48 hours.
    2. Top starred AI/ML repositories created in the last 7 days.
    """
    headers = {
        "Accept": "application/vnd.github+json"
    }
    if config.GITHUB_TOKEN:
        headers["Authorization"] = f"token {config.GITHUB_TOKEN}"
        
    base_url = "https://api.github.com/search/repositories"
    
    # Calculate dates
    now = datetime.now(timezone.utc)
    date_48h_ago = (now - timedelta(days=2)).strftime("%Y-%m-%d")
    date_7d_ago = (now - timedelta(days=7)).strftime("%Y-%m-%d")
    
    repos = {}
    
    # 1. Fetch general trending (created last 48h, sorted by stars)
    try:
        q_general = f"created:>{date_48h_ago}"
        params = {
            "q": q_general,
            "sort": "stars",
            "order": "desc",
            "per_page": config.MAX_GITHUB_REPOS
        }
        
        response = requests.get(base_url, headers=headers, params=params, timeout=15)
        if response.status_code == 200:
            items = response.json().get("items", [])
            for item in items:
                repo_id = item["id"]
                repos[repo_id] = {
                    "name": item["full_name"],
                    "description": item.get("description") or "No description provided.",
                    "stars": item["stargazers_count"],
                    "language": item.get("language") or "Unknown",
                    "url": item["html_url"],
                    "category": "General Dev"
                }
        else:
            logger.warning(f"Failed to fetch general trending GitHub repos: {response.status_code} - {response.text}")
    except Exception as e:
        logger.error(f"Error fetching general GitHub trending: {e}")

    # 2. Fetch AI/ML trending (created last 7 days, topic:ai/ml, sorted by stars)
    try:
        # Use longer window for AI since it's more specific
        q_ai = f"created:>{date_7d_ago} (topic:ai OR topic:machine-learning OR topic:llm OR topic:deep-learning)"
        params = {
            "q": q_ai,
            "sort": "stars",
            "order": "desc",
            "per_page": config.MAX_GITHUB_REPOS
        }
        
        response = requests.get(base_url, headers=headers, params=params, timeout=15)
        if response.status_code == 200:
            items = response.json().get("items", [])
            for item in items:
                repo_id = item["id"]
                if repo_id in repos:
                    # Upgrade category to AI/ML if it was already fetched
                    repos[repo_id]["category"] = "AI/ML Dev"
                else:
                    repos[repo_id] = {
                        "name": item["full_name"],
                        "description": item.get("description") or "No description provided.",
                        "stars": item["stargazers_count"],
                        "language": item.get("language") or "Unknown",
                        "url": item["html_url"],
                        "category": "AI/ML Dev"
                    }
        else:
            logger.warning(f"Failed to fetch AI trending GitHub repos: {response.status_code} - {response.text}")
    except Exception as e:
        logger.error(f"Error fetching AI GitHub trending: {e}")

    # Sort combined results by stars descending and limit
    sorted_repos = sorted(repos.values(), key=lambda x: x["stars"], reverse=True)
    trending_list = sorted_repos[:config.MAX_GITHUB_REPOS]
    
    logger.info(f"Successfully fetched {len(trending_list)} trending GitHub repositories.")
    return trending_list
