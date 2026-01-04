# AI Chatbot with Streamlit

A simple AI chatbot application built with Python and Streamlit powered by Google Gemini API for basic text conversations.

## Features

- 🤖 Powered by Google Gemini API (free tier available)
- 💬 Simple and clean chat interface
- 🔍 **Real-time web search** - Enable Google Search grounding for up-to-date information
- 🔐 Secure API key management via environment variables or UI input
- ⚡ Real-time conversation with AI
- 🎨 Clean, modern Streamlit UI

## Prerequisites

- Python 3.8 or higher
- Google Gemini API key (free to get)

## Installation

1. **Clone or download this repository**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables (optional)**
   
   Create a `.env` file in the project root:
   ```env
   GEMINI_API_KEY=your_gemini_api_key_here
   ```
   
   Or you can enter your API key directly in the Streamlit UI.

## Usage

1. **Run the Streamlit application**
   ```bash
   streamlit run app.py
   ```

2. **Configure your API**
   - Enter your Gemini API key in the sidebar (or use the one from `.env` file)
   - Optionally enable "Real-Time Web Search" toggle for current information
   - Start chatting!

3. **Chat with the AI**
   - Type your message in the chat input at the bottom
   - Press Enter or click send
   - The AI will respond in real-time

## Getting Your Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key" or "Get API Key"
4. Copy your API key
5. Paste it in the Streamlit sidebar or add it to your `.env` file

**Note:** Gemini API offers a free tier with generous usage limits, perfect for personal projects!

## Project Structure

```
.
├── app.py              # Main Streamlit application
├── chatbot.py          # Core chatbot logic with API integration
├── config.py           # Configuration management
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
├── .gitignore         # Git ignore file
└── README.md          # This file
```

## Configuration

You can customize the default Gemini model in `config.py`:
- `GEMINI_MODEL`: Default Gemini model (default: "gemini-2.5-flash")

**Current stable models (as of 2025):**
- `gemini-2.5-flash` - Best price-performance, well-rounded capabilities (recommended)
- `gemini-2.5-pro` - Higher quality responses
- `gemini-2.0-flash` - Second generation workhorse model
- `gemini-3-flash-preview` - Latest preview model
- `gemini-3-pro-preview` - Most powerful model (preview)

Check all available models and their capabilities at: [Gemini API Models Documentation](https://ai.google.dev/gemini-api/docs/models)

## Web Search Feature

The chatbot supports **real-time web search** using Gemini's Google Search grounding capability:

- **Enable/Disable**: Toggle "Real-Time Web Search" in the sidebar
- **How it works**: When enabled, the chatbot can search Google for current information
- **Supported models**: Models like `gemini-2.5-flash` and `gemini-2.5-pro` support search grounding
- **Use cases**: 
  - Current events and news
  - Real-time data (stock prices, weather, etc.)
  - Latest information on any topic

**Note**: Web search may consume more API tokens and might have different rate limits. The feature automatically uses Google Search to find relevant, up-to-date information when answering queries.

## Error Handling

The application includes comprehensive error handling for:
- Invalid API keys
- API rate limits
- Network errors
- Authentication failures

Error messages are displayed in the chat interface to help you troubleshoot issues.

## Notes

- Conversations are session-based and will be cleared when you refresh the page
- API keys entered in the UI are stored in session state (not persisted)
- For production use, always use environment variables for API keys

## License

This project is open source and available for personal and educational use.

## Troubleshooting

**Issue: "Invalid API key" error**
- Verify your Gemini API key is correct
- Check if the API key has the necessary permissions
- Make sure you copied the entire API key without any extra spaces

**Issue: "Rate limit exceeded" error**
- Wait a few moments before trying again
- Check your API usage limits on the provider's dashboard

**Issue: Application won't start**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.8+)

