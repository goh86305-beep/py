# 🤖 Advanced Content Analyzer Bot

## 📋 Description
An advanced Telegram bot that uses Gemini API to analyze texts and content. The bot is capable of discovering main topics, extracting key points, splitting long content, and providing improvement suggestions.

## ✨ Key Features

### 🔍 Content Analysis
- **Main Topic Discovery**: Identify the core idea of the text
- **Key Points Extraction**: Extract 3-5 main points
- **Ideas Analysis**: Understand main concepts and ideas
- **Keywords Extraction**: Extract important words and phrases
- **Tone and Style**: Analyze writing style and approach

### 🧩 Long Text Processing
- **Automatic Splitting**: Split long texts into analyzable chunks
- **Results Merging**: Combine chunk analysis into comprehensive results
- **Memory Management**: Optimize memory and time usage

### 💡 Development Suggestions
- **Content Improvements**: Suggestions to improve text quality
- **Idea Development**: Suggestions to expand topics
- **Style Improvements**: Tips to improve writing style

### 📊 Statistics System
- **Analysis Tracking**: Count successful and failed analyses
- **Activity Levels**: Classify users by their activity
- **Analysis Quality**: Evaluate result accuracy

## 🚀 Installation and Setup

### Requirements
- Python 3.8+
- Google Cloud account with Gemini API
- Telegram bot

### Steps

1. **Install Requirements**:
```bash
pip install -r requirements.txt
```

2. **Setup Environment Variables**:
```python
BOT_TOKEN = "your_telegram_bot_token"
GEMINI_API_KEY = "your_gemini_api_key"
```

3. **Run the Bot**:
```bash
python advanced_content_analyzer_bot.py
```

## 📱 Bot Usage

### Basic Commands
- `/start` - Start the bot
- `/help` - Help
- `/stats` - Statistics
- `/cancel` - Cancel current analysis

### How to Use
1. Send `/start` to start the bot
2. Send the text you want to analyze
3. Wait for analysis to complete
4. Get detailed and organized results

## 🏗️ Technical Architecture

### Main Classes

#### `ContentAnalyzer`
- **`analyze_content()`**: Main content analysis
- **`_split_content()`**: Split long texts
- **`_analyze_chunk()`**: Analyze single chunk
- **`_merge_analysis()`**: Merge analysis results

#### `TelegramBot`
- **`start()`**: Start command
- **`handle_text_message()`**: Handle text messages
- **`_start_analysis()`**: Start analysis process
- **`_send_analysis_results()`**: Send results

### Model Settings
- **MAX_TOKENS**: 8192
- **CHUNK_SIZE**: 4000 characters
- **MAX_CHUNKS**: 10 chunks maximum

## 🔧 Customization

### Modify Analysis Settings
```python
# In ContentAnalyzer class
MAX_TOKENS = 16384  # Increase token count
CHUNK_SIZE = 6000   # Increase chunk size
MAX_CHUNKS = 15     # Increase chunk count
```

### Customize Prompts
```python
def _create_analysis_prompt(self, chunk: str, chunk_num: int, total_chunks: int) -> str:
    # Customize prompt according to your needs
    return f"""
    Custom content analysis...
    {chunk}
    """
```

## 📈 Performance and Optimization

### Speed Optimization
- Use `asyncio` for concurrent operations
- Delay between API requests to avoid rate limits
- Efficient HTTP session management

### Accuracy Improvement
- Clean content from special characters
- Smart text splitting
- API error handling

## 🛡️ Security

### Data Protection
- No storage of sent content
- Anonymous statistics
- Encrypted communications

### Usage Limits
- Maximum text size limit
- Limited number of requests
- Usage monitoring

## 🐛 Troubleshooting

### Common Issues

#### API Error
```
❌ Analysis Error
Cause: API Error: 429
Solution: Wait a bit and try again
```

#### Text Too Short
```
⚠️ Text is too short. Send a longer text for better analysis.
```

#### Analysis in Progress
```
⏳ You have an analysis in progress. Wait until it's done or use /cancel
```

### Suggested Solutions
1. Check internet connection
2. Send clear and organized texts
3. Wait for analysis to complete
4. Use `/cancel` if it takes too long

## 🔮 Future Development

### Proposed Features
- **Multi-language Support**: Analyze texts in different languages
- **Image Analysis**: Use Gemini Vision
- **Export Results**: Save analyses in different formats
- **Text Comparison**: Compare multiple texts
- **Sentiment Analysis**: Determine text tone

### Technical Improvements
- **Database**: Save previous analyses
- **Advanced API**: Use Gemini Pro
- **Parallel Processing**: Improve analysis speed
- **Artificial Intelligence**: Learn from user preferences

## 📞 Support

### Help
- Use `/help` for assistance
- Review this file for technical details
- Contact developer for additional help

### Bug Reports
- Describe the problem in detail
- Attach error messages
- Specify steps that led to the problem

## 📄 License

This project is licensed under the MIT License. You can use and modify it freely.

## 🙏 Acknowledgments

- Google Gemini API for artificial intelligence
- python-telegram-bot for the library
- Arabic developer community

---

**This bot was developed with the latest technologies and best practices** 🚀