import anthropic
from typing import Dict, Optional, List, Any
from .config import config
from .logger import get_logger

logger = get_logger(__name__)

class ContentStrategist:
    def __init__(self, api_key: str):
        self.client = anthropic.Anthropic(api_key=api_key)
        # Use the configured enterprise model
        self.model = config.AI_MODEL 

    def generate_strategy(self, media_info: Dict[str, Any], language: str = "English") -> str:
        """Generates a comprehensive content strategy based on media metadata."""
        
        prompt = f"""
        You are SaveIQ AI, an elite digital marketing strategist and content growth hacker.
        
        Analyze the following media content and provide a viral growth strategy.
        
        ### Media Metadata
        - **Title**: {media_info.get('title')}
        - **Uploader**: {media_info.get('uploader')}
        - **Views**: {media_info.get('view_count')}
        - **Description**: {media_info.get('description', '')[:500]}... (truncated)
        
        ### Your Task
        Provide a response in **{language}**.
        
        1.  **Viral Potential Score (0-100)**: Analyze the title/topic for virality. Explain why.
        2.  **Key Hook Identification**: What is the most gripping part of this topic?
        3.  **Cross-Platform Strategy**:
            *   **YouTube**: Suggest 3 clickbait thumbnails and 3 SEO-optimized titles.
            *   **Instagram/TikTok**: Suggest a 60-second Reel script structure.
            *   **Twitter/X**: Write a thread hook (first tweet).
            *   **LinkedIn**: Write a professional insight post based on this.
        4.  **Audience Persona**: Who specifically should watch this?
        
        Format the output clearly with Markdown headers.
        """
        
        return self._send_request(prompt)

    def repurpose_content(self, text_content: str, platform: str, language: str = "English") -> str:
        """Repurposes existing text/transcript for a specific platform."""
        
        prompts = {
            "Blog Post": "Write a high-ranking SEO blog post based on this content. Use H1, H2, H3 headers.",
            "Newsletter": "Write an engaging email newsletter sharing the key insights from this content. Subject line included.",
            "Tweet Thread": "Turn this into a viral Twitter thread (10 tweets max).",
            "LinkedIn Article": "Write a thought leadership article for LinkedIn based on these insights."
        }
        
        specific_instruction = prompts.get(platform, "Summarize this content.")
        
        prompt = f"""
        You are SaveIQ AI.
        Task: {specific_instruction}
        Language: {language}
        
        Content Source:
        {text_content[:2000]}...
        """
        
        return self._send_request(prompt)

    def chat(self, user_query: str, context: str, language: str = "English") -> str:
        """Interactive chat about the content."""
        prompt = f"""
        You are SaveIQ AI.
        Context: {context}
        
        User Query: {user_query}
        Language: {language}
        
        Answer helpfuly and concisely.
        """
        return self._send_request(prompt)

    def _send_request(self, prompt: str) -> str:
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                temperature=0.7,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return message.content[0].text
        except Exception as e:
            logger.error(f"AI Request failed: {e}")
            return f"Error communicating with AI: {str(e)}"
