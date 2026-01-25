"""
Core chatbot implementation for Google Gemini API - Quiz/Question Generation Assistant.
"""

# Lazy import for google.generativeai to avoid import errors
_genai = None
from typing import Optional
import time
from config import Config 

def _get_genai():
    """Lazy import of google.generativeai."""
    global _genai
    if _genai is None:
        try:
            import google.generativeai as genai_module
            _genai = genai_module
        except ImportError as e:
            raise ImportError(f"Failed to import google.generativeai: {e}")
    return _genai

class Chatbot:
    """Chatbot class for Gemini API - Specialized for quiz and question generation."""
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the chatbot with Gemini API.
        
        Args:
            api_key: Gemini API key (optional, uses config if not provided)
        """
        # Get API key from parameter or config
        if api_key:
            self.api_key = api_key
        else:
            self.api_key = Config.get_api_key()
        
        if not self.api_key:
            raise ValueError("Gemini API key is required")
        
        # Initialize Gemini API client
        genai = _get_genai()
        genai.configure(api_key=self.api_key)
        self.model = Config.GEMINI_MODEL
        self.system_prompt = Config.SYSTEM_PROMPT
    
    def chat(self, message: str, enable_web_search: bool = False) -> str:
        """
        Send a message to the AI and get a response.
        
        Args:
            message: User's message text
            enable_web_search: Enable web search for real-time information
            
        Returns:
            AI response text
            
        Raises:
            Exception: If API call fails
        """
        if not message or not message.strip():
            return "Please provide a valid message."
        
        try:
            return self._chat_gemini(message, enable_web_search)
        except Exception as e:
            # Don't wrap the error message if it's already a formatted error
            if "⚠️" in str(e) or "❌" in str(e) or "\n" in str(e):
                raise e
            raise Exception(f"Error communicating with Gemini API: {str(e)}")
    
    def _chat_gemini(self, message: str, enable_web_search: bool = False, max_retries: int = 3) -> str:
        """Handle Gemini API chat request with retry logic for rate limits."""
        for attempt in range(max_retries):
            try:
                genai = _get_genai()
                
                # Configure tools for web search if enabled
                tools = None
                if enable_web_search:
                    try:
                        import google.generativeai.protos as protos
                        # Create Google Search tool using protos
                        google_search_tool = protos.Tool(
                            google_search=protos.GoogleSearch()
                        )
                        tools = [google_search_tool]
                    except (AttributeError, ImportError):
                        # If protos doesn't work, continue without web search
                        pass
                
                # Create model with system instruction (quiz-focused prompt) and optional tools
                model = genai.GenerativeModel(
                    self.model,
                    system_instruction=self.system_prompt,
                    tools=tools
                )
                response = model.generate_content(message)
                
                # Check if response has text
                if not response.text:
                    raise Exception("Empty response from Gemini API")
                    
                return response.text.strip()
                
            except Exception as e:
                error_msg = str(e).lower()
                error_type = type(e).__name__
                
                # More specific rate limit detection - only for actual rate/quota errors
                is_rate_limit = (
                    "429" in error_msg or
                    "resource exhausted" in error_msg or
                    "quota exceeded" in error_msg or
                    ("rate limit" in error_msg and "exceeded" in error_msg) or
                    ("quota" in error_msg and "exceeded" in error_msg)
                )
                
                if is_rate_limit:
                    if attempt < max_retries - 1:
                        # Exponential backoff: wait 2^attempt seconds (1s, 2s, 4s)
                        wait_time = min(2 ** attempt, 10)  # Cap at 10 seconds
                        time.sleep(wait_time)
                        continue
                    else:
                        raise Exception(
                            "⚠️ Gemini API rate limit exceeded.\n\n"
                            "**Free tier limits:**\n"
                            "• 5 requests per minute (RPM)\n"
                            "• 250,000 tokens per minute (TPM)\n"
                            "• 100 requests per day (RPD)\n\n"
                            "**What you can do:**\n"
                            "• Wait 1-2 minutes and try again\n"
                            "• Check your API usage at: https://makersuite.google.com/app/apikey\n"
                            "• Consider upgrading to a paid tier for higher limits (Tier 1: 150 RPM)\n"
                            "• Reduce the frequency of your requests"
                        )
                # Handle model not found errors (404)
                elif "404" in error_msg or "not found" in error_msg or error_type == "NotFound":
                    raise Exception(
                        f"❌ Model '{self.model}' not found or not available.\n\n"
                        "**Current stable models:**\n"
                        "• `gemini-2.5-flash` (stable, best price-performance)\n"
                        "• `gemini-2.5-pro` (stable, higher quality)\n"
                        "• `gemini-2.0-flash` (stable)\n"
                        "• `gemini-3-flash-preview` (preview, latest)\n"
                        "• `gemini-3-pro-preview` (preview, most powerful)\n\n"
                        "**To fix:**\n"
                        "• Update GEMINI_MODEL in your .env file or config.py\n"
                        "• Or set it in the environment variable: GEMINI_MODEL=gemini-2.5-flash\n"
                        "• Check all available models at: https://ai.google.dev/gemini-api/docs/models"
                    )
                # Handle authentication errors
                elif any(keyword in error_msg for keyword in ["api_key", "authentication", "permission", "invalid", "401", "403"]):
                    raise Exception(
                        "❌ Invalid Gemini API key or insufficient permissions.\n\n"
                        "Please check:\n"
                        "• Your API key is correct\n"
                        "• The API key has proper permissions\n"
                        "• Get a new key at: https://makersuite.google.com/app/apikey"
                    )
                # Handle other errors - show the actual error for debugging
                else:
                    if attempt < max_retries - 1 and ("503" in error_msg or "service unavailable" in error_msg):
                        # Retry for service errors
                        wait_time = min(2 ** attempt, 5)
                        time.sleep(wait_time)
                        continue
                    # Show the actual error message to help debug what's really happening
                    raise Exception(f"Gemini API error: {str(e)}\n\nError type: {error_type}")
        
        raise Exception("Failed to get response from Gemini API after multiple retries.")

