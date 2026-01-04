"""
Core chatbot implementation supporting OpenAI and Google Gemini APIs.
"""

import openai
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
    """Chatbot class that supports both OpenAI and Gemini APIs."""
    
    def __init__(self, api_provider: str = "openai", api_key: Optional[str] = None):
        """
        Initialize the chatbot with the specified API provider.
        
        Args:
            api_provider: API provider name ('openai' or 'gemini')
            api_key: API key for the provider (optional, uses config if not provided)
        """
        self.api_provider = api_provider.lower()
        
        # Get API key from parameter or config
        if api_key:
            self.api_key = api_key
        else:
            self.api_key = Config.get_api_key(self.api_provider)
        
        # Initialize API client based on provider
        if self.api_provider == "openai":
            if not self.api_key:
                raise ValueError("OpenAI API key is required")
            openai.api_key = self.api_key
            self.client = openai.OpenAI(api_key=self.api_key)
            self.model = Config.OPENAI_MODEL
        elif self.api_provider == "gemini":
            if not self.api_key:
                raise ValueError("Gemini API key is required")
            genai = _get_genai()
            genai.configure(api_key=self.api_key)
            self.model = Config.GEMINI_MODEL
        else:
            raise ValueError(f"Unsupported API provider: {api_provider}")
    
    def chat(self, message: str, enable_web_search: bool = False) -> str:
        """
        Send a message to the AI and get a response.
        
        Args:
            message: User's message text
            enable_web_search: Enable web search for real-time information (Gemini only)
            
        Returns:
            AI response text
            
        Raises:
            Exception: If API call fails
        """
        if not message or not message.strip():
            return "Please provide a valid message."
        
        try:
            if self.api_provider == "openai":
                return self._chat_openai(message)
            elif self.api_provider == "gemini":
                return self._chat_gemini(message, enable_web_search)
        except Exception as e:
            # Don't wrap the error message if it's already a formatted error
            if "⚠️" in str(e) or "❌" in str(e) or "\n" in str(e):
                raise e
            raise Exception(f"Error communicating with {self.api_provider} API: {str(e)}")
    
    def _chat_openai(self, message: str) -> str:
        """Handle OpenAI API chat request."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "user", "content": message}
                ],
                temperature=0.7,
                max_tokens=1000
            )
            return response.choices[0].message.content.strip()
        except openai.AuthenticationError:
            raise Exception("Invalid OpenAI API key. Please check your credentials.")
        except openai.RateLimitError:
            raise Exception("OpenAI API rate limit exceeded. Please try again later.")
        except openai.APIError as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    def _chat_gemini(self, message: str, enable_web_search: bool = False, max_retries: int = 3) -> str:
        """Handle Gemini API chat request with retry logic for rate limits."""
        for attempt in range(max_retries):
            try:
                # Configure tools for web search if enabled
                # Google Search grounding is enabled via tools parameter
                if enable_web_search:
                    # Enable Google Search grounding using protos format
                    # Note: This requires a model that supports search grounding
                    # Models like gemini-2.5-flash, gemini-2.5-pro support this
                    try:
                        genai = _get_genai()
                        import google.generativeai.protos as protos
                        # Create Google Search tool using protos
                        # API requires 'google_search', not 'google_search_retrieval'
                        google_search_tool = protos.Tool(
                            google_search=protos.GoogleSearch()
                        )
                        tools = [google_search_tool]
                        model = genai.GenerativeModel(self.model, tools=tools)
                        response = model.generate_content(message)
                    except AttributeError as attr_error:
                        # If protos.GoogleSearch doesn't exist, try alternative approach
                        try:
                            # Try creating the tool using a dictionary-like approach
                            genai = _get_genai()
                            model = genai.GenerativeModel(self.model)
                            import google.generativeai.protos as protos
                            # Create tool with google_search field
                            tool_dict = {'google_search': {}}
                            tools = [protos.Tool(**tool_dict)]
                            response = model.generate_content(message, tools=tools)
                        except Exception:
                            raise Exception(
                                f"❌ Failed to enable web search.\n\n"
                                f"Error: {str(attr_error)}\n\n"
                                "**Possible solutions:**\n"
                                "• Update google-generativeai: pip install --upgrade google-generativeai\n"
                                "• Ensure you're using gemini-2.5-flash or gemini-2.5-pro\n"
                                "• Check API documentation for the correct tool format"
                            )
                    except Exception as proto_error:
                        # If protos method fails, provide helpful error
                        error_str = str(proto_error)
                        if "google_search_retrieval" in error_str.lower():
                            # The API is rejecting google_search_retrieval
                            # This might be a library version issue
                            raise Exception(
                                f"❌ Web search configuration error.\n\n"
                                f"Error: {error_str}\n\n"
                                "**Solution:**\n"
                                "• Update the google-generativeai library:\n"
                                "  pip install --upgrade google-generativeai\n\n"
                                "• Then restart your Streamlit application\n\n"
                                "The library version you're using may have compatibility issues.\n"
                                "Updating should fix this."
                            )
                        else:
                            raise Exception(
                                f"❌ Failed to enable web search.\n\n"
                                f"Error: {error_str}\n\n"
                                "**Possible solutions:**\n"
                                "• Update google-generativeai: pip install --upgrade google-generativeai\n"
                                "• Ensure you're using a model that supports search grounding\n"
                                "  (gemini-2.5-flash, gemini-2.5-pro, gemini-2.0-flash)\n"
                                "• Check if your API key has access to search grounding features\n"
                                "• Web search may not be available in your region or API tier"
                            )
                else:
                    genai = _get_genai()
                    model = genai.GenerativeModel(self.model)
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

