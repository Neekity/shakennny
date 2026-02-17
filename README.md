# Tech News Curation System

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Powered by Claude](https://img.shields.io/badge/Powered%20by-Claude%20AI-orange.svg)](https://www.anthropic.com/)

An intelligent, AI-powered system that automatically curates high-quality tech articles from multiple sources and publishes them as Twitter/X threads. Uses Claude AI for sophisticated content scoring and selection.

## Features

- **Multi-Source Content Aggregation**: Fetches articles from HackerNews, Reddit, Dev.to, and custom RSS feeds
- **AI-Powered Scoring**: Uses Claude 3.5 Sonnet to evaluate articles based on quality, relevance, educational value, and practicality
- **Smart Deduplication**: Removes duplicate articles using title similarity (fuzzy matching), URL matching, and content hashing
- **Content Enrichment**: Extracts full article content using Trafilatura for comprehensive analysis
- **Automatic Publishing**: Generates and posts Twitter/X threads with top-rated articles
- **Custom API URL Support**: Configure custom API endpoints for proxies or alternative Claude API hosts
- **Immutable Data Patterns**: Thread-safe, predictable data structures throughout the codebase
- **Comprehensive Error Handling**: Graceful degradation with detailed logging at every stage
- **GitHub Actions Automation**: Runs automatically on a daily schedule with zero maintenance
- **Configurable Pipeline**: Flexible YAML-based configuration for sources, scoring criteria, and publishing rules
- **SQLite Storage**: Persistent article tracking and score caching to avoid redundant API calls
- **Rate Limiting & Retry Logic**: Built-in protection against API rate limits with exponential backoff

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Curation Pipeline                        │
└─────────────────────────────────────────────────────────────┘

    1. Fetch Articles (Parallel)
       ├── Hacker News API
       ├── Reddit API (PRAW)
       ├── Dev.to API
       └── RSS Feeds (feedparser)

    2. Normalize → Standard Article Format
       └── Immutable Article objects

    3. Deduplicate → Remove Duplicates
       ├── URL matching
       ├── Title similarity (RapidFuzz)
       └── Content hashing

    4. Enrich (Parallel) → Extract Full Content
       └── Trafilatura content extraction

    5. Score with AI → Claude 3.5 Sonnet
       ├── Quality (25%)
       ├── Relevance (25%)
       ├── Educational Value (25%)
       └── Practical Applicability (25%)

    6. Select Top Articles → Diversity & Quality
       ├── Top N articles
       ├── Max per source limit
       └── Diversity scoring

    7. Generate Thread → Format for Twitter/X
       └── Intro + Article tweets + Outro

    8. Publish → Post Thread
       └── Twitter/X API (Tweepy)
```

### Components

- **Fetchers**: Parallel article collection from multiple sources with error isolation
- **Processors**: Normalization, deduplication, and content enrichment
- **Scorer**: AI-powered article evaluation using Claude with caching
- **Publishers**: Content selection and Twitter/X thread generation
- **Storage**: SQLite database for article tracking and score caching
- **Utils**: Rate limiting, retry logic, logging, and text processing

## Installation

### Prerequisites

- **Python 3.11 or higher**
- **API Keys**:
  - [Anthropic API Key](https://console.anthropic.com/) (Claude AI)
  - [Twitter/X Developer Account](https://developer.twitter.com/) with API access
  - [Reddit API Credentials](https://www.reddit.com/prefs/apps) (optional, for Reddit source)

### Step-by-Step Setup

1. **Clone the repository**:

```bash
git clone <repository-url>
cd shakennny
```

2. **Create a virtual environment** (recommended):

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:

```bash
pip install -r requirements.txt
```

4. **Create environment file**:

```bash
cp .env.example .env
```

5. **Configure your API keys** in `.env`:

```bash
# Anthropic API
ANTHROPIC_API_KEY=your_anthropic_api_key_here
ANTHROPIC_API_URL=https://api.anthropic.com  # Optional: custom API endpoint for proxies

# Twitter/X API
TWITTER_API_KEY=your_twitter_api_key_here
TWITTER_API_SECRET=your_twitter_api_secret_here
TWITTER_ACCESS_TOKEN=your_twitter_access_token_here
TWITTER_ACCESS_SECRET=your_twitter_access_secret_here

# Reddit API (optional)
REDDIT_CLIENT_ID=your_reddit_client_id_here
REDDIT_CLIENT_SECRET=your_reddit_client_secret_here
REDDIT_USER_AGENT=tech-news-curator/1.0

# Configuration
LOG_LEVEL=INFO
DATABASE_PATH=data/tech_news.db
```

6. **Create data directory**:

```bash
mkdir -p data
```

7. **Verify installation**:

```bash
python src/main.py
```

## Configuration

### Main Configuration (`config/config.yaml`)

Configure sources, scoring criteria, and publishing rules:

```yaml
sources:
  hackernews:
    enabled: true
    max_items: 30
    min_score: 50

  reddit:
    enabled: true
    subreddits:
      - programming
      - technology
      - python
      - javascript
    min_upvotes: 100
    max_items_per_sub: 20

  devto:
    enabled: true
    tags:
      - python
      - javascript
      - webdev
      - ai
      - machinelearning
    max_items: 30

  rss:
    enabled: true
    feeds:
      - url: https://martinfowler.com/feed.atom
        name: Martin Fowler
      - url: https://blog.golang.org/feed.atom
        name: Go Blog

scoring:
  model: claude-3-5-sonnet-20241022
  batch_size: 10
  min_score: 70
  cache_days: 7
  criteria:
    quality:
      weight: 25
      description: Originality, depth, accuracy
    relevance:
      weight: 25
      description: Tech audience fit
    educational:
      weight: 25
      description: Learning value
    practical:
      weight: 25
      description: Applicability

publishing:
  top_n: 8
  max_per_source: 3
  min_diversity_score: 0.3
  thread_intro: "🚀 Daily Tech Digest - Top articles curated by AI"

deduplication:
  title_similarity_threshold: 0.85
  url_match: true
  content_hash: true

logging:
  level: INFO
  format: "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
```

### Prompts Configuration (`config/prompts.yaml`)

Customize AI prompts and tweet templates:

```yaml
scoring_prompt: |
  You are an AI content curator evaluating tech articles for a daily digest.

  Analyze the following article and score it on 4 criteria (0-25 points each):

  1. QUALITY (0-25): Originality, depth, accuracy, writing quality
  2. RELEVANCE (0-25): Fit for tech audience
  3. EDUCATIONAL (0-25): Learning value
  4. PRACTICAL (0-25): Applicability

  Article Title: {title}
  Article URL: {url}
  Source: {source}
  Article Content: {content}

  Respond with a JSON object in this exact format:
  {{
    "quality_score": <0-25>,
    "relevance_score": <0-25>,
    "educational_score": <0-25>,
    "practical_score": <0-25>,
    "total_score": <sum of all scores>,
    "summary": "<2-3 sentence summary>",
    "reasoning": "<brief explanation>"
  }}

thread_intro_template: |
  🚀 Daily Tech Digest - {date}

  Top {count} articles curated by AI from {sources}

  Thread 👇

article_tweet_template: |
  {rank}. {title}

  {summary}

  🔗 {url}
  📊 Score: {score}/100
  📰 via {source}

thread_outro_template: |
  That's it for today!

  Follow for daily curated tech content.
  Powered by Claude AI 🤖
```

### Customization Options

| Configuration | Description | Example |
|--------------|-------------|---------|
| **Add RSS Feeds** | Edit `config/config.yaml` under `sources.rss.feeds` | Add your favorite tech blogs |
| **Adjust Scoring Weights** | Modify weights in `scoring.criteria` | Prioritize educational content |
| **Change Selection Count** | Update `publishing.top_n` | Publish more/fewer articles |
| **Source Limits** | Adjust `max_per_source` | Balance source diversity |
| **Customize Prompts** | Edit `config/prompts.yaml` | Tailor AI evaluation criteria |
| **Custom API Endpoint** | Set `ANTHROPIC_API_URL` in `.env` | Use proxy or alternative host |

## API Keys Setup Guide

### Anthropic (Claude AI)

1. Visit [Anthropic Console](https://console.anthropic.com/)
2. Sign up or log in
3. Navigate to **API Keys**
4. Click **Create Key**
5. Copy the key and add to `.env` as `ANTHROPIC_API_KEY`

**Cost**: Pay-as-you-go pricing. Estimated $15-60/month for daily curation.

### Twitter/X API

1. Visit [Twitter Developer Portal](https://developer.twitter.com/en/portal/dashboard)
2. Create a new **App** (or use existing)
3. Navigate to **Keys and Tokens**
4. Generate:
   - API Key & Secret
   - Access Token & Secret
5. Add all credentials to `.env`

**Permissions Required**: Read and Write access

**Cost**: Free tier includes 1,500 tweets/month (sufficient for daily threads)

### Reddit API (Optional)

1. Visit [Reddit Apps](https://www.reddit.com/prefs/apps)
2. Click **Create App** or **Create Another App**
3. Select **script** type
4. Fill in name and redirect URI (use `http://localhost:8080`)
5. Copy **client ID** (under app name) and **secret**
6. Add to `.env` as `REDDIT_CLIENT_ID` and `REDDIT_CLIENT_SECRET`

**Cost**: Free (60 requests/minute limit)

## Usage

### Manual Execution

Run the curation pipeline manually:

```bash
python src/main.py
```

**Pipeline Stages**:
1. Fetches articles from all enabled sources
2. Normalizes and deduplicates content
3. Enriches articles with full content
4. Scores articles using Claude AI
5. Selects top articles based on quality and diversity
6. Generates Twitter/X thread
7. Posts thread to your account

**Expected Output**:
```
2026-02-17 09:00:00 | INFO     | Starting tech news curation system
2026-02-17 09:00:01 | INFO     | Fetched 30 articles from hackernews
2026-02-17 09:00:02 | INFO     | Fetched 25 articles from reddit
2026-02-17 09:00:03 | INFO     | Total articles fetched: 85
2026-02-17 09:00:04 | INFO     | Normalized 85/85 articles
2026-02-17 09:00:05 | INFO     | Unique articles after deduplication: 72
2026-02-17 09:00:10 | INFO     | Scored 72 articles
2026-02-17 09:00:11 | INFO     | Selected 8 top articles
2026-02-17 09:00:12 | INFO     | Thread posted: https://twitter.com/i/web/status/123456789
2026-02-17 09:00:12 | INFO     | Pipeline completed successfully
```

### GitHub Actions (Automated)

The system runs automatically via GitHub Actions on a daily schedule.

#### Setup GitHub Secrets

1. Navigate to your repository on GitHub
2. Go to **Settings** → **Secrets and variables** → **Actions**
3. Click **New repository secret**
4. Add the following secrets:

| Secret Name | Description |
|------------|-------------|
| `ANTHROPIC_API_KEY` | Your Anthropic API key |
| `TWITTER_API_KEY` | Twitter API key |
| `TWITTER_API_SECRET` | Twitter API secret |
| `TWITTER_ACCESS_TOKEN` | Twitter access token |
| `TWITTER_ACCESS_SECRET` | Twitter access token secret |
| `REDDIT_CLIENT_ID` | Reddit client ID (optional) |
| `REDDIT_CLIENT_SECRET` | Reddit client secret (optional) |

#### Schedule Configuration

The workflow runs daily at **9 AM UTC** (configured in `.github/workflows/daily_curation.yml`):

```yaml
on:
  schedule:
    - cron: '0 9 * * *'  # 9 AM UTC daily
  workflow_dispatch:  # Allow manual triggers
```

**To change the schedule**:
- Edit the cron expression
- Use [crontab.guru](https://crontab.guru/) for help

#### Manual Trigger

1. Go to **Actions** tab in your repository
2. Select **Daily Tech News Curation** workflow
3. Click **Run workflow**
4. Select branch and click **Run workflow**

### Testing

Run the test suite to verify everything works:

```bash
# Run all tests
pytest

# Run with coverage report
pytest --cov=src --cov-report=term-missing

# Run specific test categories
pytest -m unit
pytest -m integration

# Run with verbose output
pytest -v

# Generate HTML coverage report
pytest --cov=src --cov-report=html
open htmlcov/index.html
```

**Test Structure**:
```
tests/
├── unit/           # Unit tests for individual components
├── integration/    # Integration tests for pipeline stages
└── fixtures/       # Test data and mocks
```

## Project Structure

```
shakennny/
├── .github/
│   └── workflows/
│       └── daily_curation.yml    # GitHub Actions workflow
├── config/
│   ├── config.yaml               # Main configuration
│   └── prompts.yaml              # AI prompts and templates
├── data/
│   └── tech_news.db              # SQLite database (auto-created)
├── src/
│   ├── config/                   # Configuration management
│   │   ├── config.py             # Config loading and validation
│   │   ├── secrets.py            # Environment variable handling
│   │   └── __init__.py
│   ├── fetchers/                 # Article fetchers
│   │   ├── base.py               # Base fetcher interface
│   │   ├── hackernews.py         # Hacker News fetcher
│   │   ├── reddit.py             # Reddit fetcher
│   │   ├── devto.py              # Dev.to fetcher
│   │   ├── rss.py                # RSS feed fetcher
│   │   └── __init__.py
│   ├── processors/               # Content processing
│   │   ├── normalizer.py         # Article normalization
│   │   ├── deduplicator.py       # Duplicate detection
│   │   ├── enricher.py           # Content extraction
│   │   └── __init__.py
│   ├── scoring/                  # AI scoring
│   │   ├── scorer.py             # Article scoring logic
│   │   ├── claude_client.py      # Claude API client
│   │   └── __init__.py
│   ├── publishers/               # Thread generation & posting
│   │   ├── selector.py           # Article selection
│   │   ├── thread_generator.py   # Thread formatting
│   │   ├── x_client.py           # Twitter/X API client
│   │   └── __init__.py
│   ├── storage/                  # Database layer
│   │   ├── models.py             # Data models
│   │   ├── db.py                 # Database connection
│   │   ├── repositories.py       # Data access layer
│   │   └── __init__.py
│   ├── utils/                    # Utilities
│   │   ├── logger.py             # Logging configuration
│   │   ├── rate_limiter.py       # Rate limiting
│   │   ├── retry.py              # Retry logic
│   │   ├── text.py               # Text processing
│   │   └── __init__.py
│   ├── orchestrator/             # Pipeline orchestration
│   │   ├── pipeline.py           # Main pipeline logic
│   │   └── __init__.py
│   └── main.py                   # Entry point
├── tests/                        # Test suite
│   ├── unit/                     # Unit tests
│   ├── integration/              # Integration tests
│   └── fixtures/                 # Test data
├── .env.example                  # Environment template
├── .gitignore                    # Git ignore rules
├── requirements.txt              # Python dependencies
├── README.md                     # This file
└── LICENSE                       # MIT License
```

## Cost Estimation

### Daily API Costs

| Service | Usage | Cost |
|---------|-------|------|
| **Anthropic Claude API** | 50-100 articles scored | $0.50-$2.00/day |
| **Twitter/X API** | 1 thread (8-10 tweets) | Free (within 1,500/month limit) |
| **Reddit API** | 5-10 requests | Free (within 60/min limit) |
| **Other APIs** | HackerNews, Dev.to, RSS | Free |

**Monthly Total**: $15-60 (primarily Claude API)

### Cost Breakdown

**Claude API Pricing** (as of 2026):
- Input: $3 per million tokens
- Output: $15 per million tokens
- Average article: ~2,000 input tokens, ~200 output tokens
- Cost per article: ~$0.01-0.02

**Calculation**:
- 100 articles/day × $0.015/article = $1.50/day
- $1.50/day × 30 days = $45/month

### Cost Optimization Tips

1. **Reduce batch size**: Lower `scoring.batch_size` to process fewer articles
2. **Increase score threshold**: Raise `scoring.min_score` to filter more aggressively
3. **Limit source items**: Reduce `sources.*.max_items` per source
4. **Disable sources**: Turn off sources you don't need
5. **Increase cache duration**: Extend `scoring.cache_days` to avoid re-scoring
6. **Use prompt caching**: Automatically enabled for repeated prompts

**Example Low-Cost Configuration**:
```yaml
scoring:
  batch_size: 5        # Process fewer articles
  min_score: 80        # Higher threshold
  cache_days: 14       # Longer cache

sources:
  hackernews:
    max_items: 20      # Fewer items per source
```

## Deployment

### GitHub Actions (Recommended)

Already configured in `.github/workflows/daily_curation.yml`.

**Setup**:
1. Add secrets to GitHub repository (see [GitHub Actions Setup](#github-actions-automated))
2. Enable Actions in repository settings
3. Workflow runs automatically at 9 AM UTC daily

**Advantages**:
- Zero maintenance
- Free compute (within GitHub Actions limits)
- Automatic error notifications
- Easy manual triggers

### Docker (Optional)

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "src/main.py"]
```

**Build and run**:

```bash
# Build image
docker build -t tech-news-curator .

# Run container
docker run --env-file .env tech-news-curator

# Run with volume for persistent database
docker run --env-file .env -v $(pwd)/data:/app/data tech-news-curator
```

### Cron Job (Linux/macOS)

```bash
# Edit crontab
crontab -e

# Add entry (runs at 9 AM daily)
0 9 * * * cd /path/to/shakennny && /path/to/venv/bin/python src/main.py >> /var/log/tech-curator.log 2>&1
```

### Cloud Platforms

**AWS Lambda**:
- Use AWS EventBridge for scheduling
- Package dependencies in Lambda layer
- Set environment variables in Lambda configuration

**Google Cloud Functions**:
- Use Cloud Scheduler for triggers
- Deploy with `gcloud functions deploy`
- Configure secrets in Secret Manager

**Heroku**:
- Use Heroku Scheduler add-on
- Deploy with `git push heroku main`
- Set config vars for API keys

## Troubleshooting

### Common Issues

#### API Key Errors

**Error**:
```
ValueError: Required environment variable 'ANTHROPIC_API_KEY' is not set
```

**Solution**:
1. Verify `.env` file exists in project root
2. Check that API key is correctly formatted
3. Ensure no extra spaces or quotes around the key
4. Restart your terminal/IDE to reload environment variables

#### Rate Limiting

**Error**:
```
HTTPError: 429 Too Many Requests
```

**Solution**:
- The system has built-in retry logic with exponential backoff
- If persistent, reduce `max_items` in `config/config.yaml`
- Check API rate limits for your tier
- Consider spreading requests over longer time periods

#### No Articles Fetched

**Error**:
```
WARNING: No articles fetched from any source
```

**Solution**:
1. Check internet connection
2. Verify source APIs are accessible (try URLs in browser)
3. Check if sources are enabled in `config/config.yaml`
4. Review logs for specific source errors
5. Test individual fetchers:
   ```bash
   python -c "from src.fetchers import HackerNewsFetcher; import asyncio; print(asyncio.run(HackerNewsFetcher().fetch()))"
   ```

#### Database Errors

**Error**:
```
sqlite3.OperationalError: no such table: articles
```

**Solution**:
- Database is auto-created on first run
- If corrupted, delete `data/tech_news.db` and restart
- Check write permissions on `data/` directory

#### Twitter/X Posting Fails

**Error**:
```
Forbidden: 403 Forbidden
```

**Solution**:
1. Verify Twitter API credentials have **Read and Write** permissions
2. Check if app has been approved for elevated access
3. Ensure access tokens match the API key/secret
4. Regenerate tokens if necessary
5. Test authentication:
   ```bash
   python -c "from src.publishers import XClient; XClient().verify_credentials()"
   ```

#### Claude API Errors

**Error**:
```
anthropic.APIError: Invalid API key
```

**Solution**:
1. Verify API key is active in [Anthropic Console](https://console.anthropic.com/)
2. Check for typos in `.env` file
3. Ensure sufficient credits in your account
4. Test API connection:
   ```bash
   python -c "from src.scoring import ArticleScorer; ArticleScorer().test_connection()"
   ```

#### Custom API URL Issues

**Error**:
```
Connection refused when using custom ANTHROPIC_API_URL
```

**Solution**:
1. Verify proxy/custom endpoint is accessible
2. Check URL format (include `https://`)
3. Ensure proxy supports Claude API format
4. Test with curl:
   ```bash
   curl -X POST $ANTHROPIC_API_URL/v1/messages \
     -H "x-api-key: $ANTHROPIC_API_KEY" \
     -H "content-type: application/json" \
     -d '{"model":"claude-3-5-sonnet-20241022","max_tokens":100,"messages":[{"role":"user","content":"test"}]}'
   ```

### Debug Mode

Enable detailed logging for troubleshooting:

```bash
# Set log level to DEBUG
export LOG_LEVEL=DEBUG
python src/main.py

# Or edit .env file
LOG_LEVEL=DEBUG
```

**Debug output includes**:
- API request/response details
- Article processing steps
- Scoring calculations
- Database queries
- Error stack traces

### Logs

Logs are output to console with timestamps and color coding:

| Level | Description | Example |
|-------|-------------|---------|
| **INFO** | Normal operations | `Fetched 30 articles from hackernews` |
| **WARNING** | Non-critical issues | `Failed to enrich article, using original` |
| **ERROR** | Failures that don't stop pipeline | `Error fetching from reddit: timeout` |
| **CRITICAL** | Fatal errors | `Pipeline failed with error: ...` |

**Log Format**:
```
2026-02-17 09:00:00 | INFO     | module:function - message
```

### Getting Help

If you encounter issues not covered here:

1. **Check existing issues**: Search [GitHub Issues](https://github.com/your-repo/issues)
2. **Enable debug logging**: Run with `LOG_LEVEL=DEBUG`
3. **Create an issue**: Include:
   - Error message and full stack trace
   - Debug logs (sanitize API keys!)
   - Configuration (sanitize secrets!)
   - Python version and OS
   - Steps to reproduce

## Contributing

Contributions are welcome! Please follow these guidelines:

### Development Setup

1. **Fork the repository**

2. **Clone your fork**:
```bash
git clone https://github.com/your-username/shakennny.git
cd shakennny
```

3. **Create a virtual environment**:
```bash
python -m venv venv
source venv/bin/activate
```

4. **Install dependencies**:
```bash
pip install -r requirements.txt
```

5. **Create a feature branch**:
```bash
git checkout -b feature/amazing-feature
```

### Code Style Guidelines

- **Type annotations**: Use type hints for all function signatures
- **Docstrings**: Write docstrings for all public functions and classes
- **PEP 8**: Follow Python style conventions
- **Immutability**: Use immutable data structures where possible (dataclasses with `frozen=True`)
- **Error handling**: Handle errors explicitly at every level
- **Logging**: Use the logger for all output (no print statements)

**Example**:
```python
from dataclasses import dataclass

@dataclass(frozen=True)
class Article:
    """Immutable article representation."""

    title: str
    url: str
    score: int | None = None

    def with_score(self, score: int) -> "Article":
        """Return new Article with updated score."""
        return Article(
            title=self.title,
            url=self.url,
            score=score
        )
```

### Testing Requirements

- Write tests for all new features
- Maintain 80%+ code coverage
- Use pytest for testing
- Follow TDD approach when possible

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=src --cov-report=term-missing

# Run specific test file
pytest tests/unit/test_scorer.py
```

### Commit Guidelines

- Use clear, descriptive commit messages
- Follow conventional commits format:
  - `feat:` New feature
  - `fix:` Bug fix
  - `docs:` Documentation changes
  - `refactor:` Code refactoring
  - `test:` Test additions/changes
  - `chore:` Maintenance tasks

**Example**:
```bash
git commit -m "feat: add support for custom RSS feed categories"
```

### Pull Request Process

1. Ensure all tests pass
2. Update documentation if needed
3. Add entry to CHANGELOG (if exists)
4. Submit PR with clear description:
   - What changes were made
   - Why the changes were needed
   - How to test the changes

### Development Tools

```bash
# Format code
black src/

# Check formatting
black --check src/

# Lint code
ruff check src/

# Type checking
mypy src/

# Run all checks
black src/ && ruff check src/ && mypy src/ && pytest
```

## License

MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Acknowledgments

- **AI Powered by**: [Anthropic Claude](https://www.anthropic.com/) - Advanced AI for intelligent content scoring
- **Article Sources**:
  - [Hacker News](https://news.ycombinator.com/) - Tech news aggregator
  - [Reddit](https://www.reddit.com/) - Community-driven content
  - [Dev.to](https://dev.to/) - Developer community platform
- **Content Extraction**: [Trafilatura](https://github.com/adbar/trafilatura) - Web content extraction
- **Fuzzy Matching**: [RapidFuzz](https://github.com/maxbachmann/RapidFuzz) - Fast string matching
- **Twitter API**: [Tweepy](https://www.tweepy.org/) - Twitter API wrapper
- **Reddit API**: [PRAW](https://praw.readthedocs.io/) - Reddit API wrapper

## Support

For issues, questions, or suggestions:

- **GitHub Issues**: [Open an issue](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **Documentation**: Check this README and inline code documentation
- **Troubleshooting**: See [Troubleshooting](#troubleshooting) section above

---

**Built with ❤️ for the tech community**

*Curating quality content, one thread at a time.*
