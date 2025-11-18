"""
OpenAI API client wrapper for agent interactions
"""
import os
import json
from typing import Dict, Any, Optional
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class OpenAIClient:
    """
    Wrapper for OpenAI API calls with error handling and retry logic
    """
    
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found in environment variables")
        
        self.client = OpenAI(api_key=api_key)
        self.model = os.getenv("OPENAI_MODEL", "gpt-4")
        self.max_tokens = int(os.getenv("OPENAI_MAX_TOKENS", "4000"))
        self.temperature = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
    
    def chat_completion(
        self,
        system_prompt: str,
        user_message: str,
        response_format: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Make a chat completion request to OpenAI
        
        Args:
            system_prompt: System prompt defining agent behavior
            user_message: User message or task content
            response_format: Optional response format specification
        
        Returns:
            Response text from the model
        """
        try:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ]
            
            params = {
                "model": self.model,
                "messages": messages,
                "temperature": self.temperature,
                "max_tokens": self.max_tokens
            }
            
            if response_format:
                params["response_format"] = response_format
            
            response = self.client.chat.completions.create(**params)
            return response.choices[0].message.content
        
        except Exception as e:
            error_detail = str(e)
            if hasattr(e, 'response') and hasattr(e.response, 'json'):
                try:
                    error_data = e.response.json()
                    if 'error' in error_data:
                        error_detail = error_data['error'].get('message', error_detail)
                except:
                    pass
            raise Exception(f"OpenAI API error: {error_detail}")
    
    def chat_completion_json(
        self,
        system_prompt: str,
        user_message: str
    ) -> Dict[str, Any]:
        """
        Make a chat completion request with JSON response format
        
        Args:
            system_prompt: System prompt defining agent behavior
            user_message: User message or task content
        
        Returns:
            Parsed JSON response as dictionary
        """
        # Models that support JSON mode
        json_supported_models = [
            "gpt-4-turbo-preview", "gpt-4-1106-preview", "gpt-4-0125-preview",
            "gpt-3.5-turbo-1106", "gpt-4o", "gpt-4o-mini", "gpt-4-turbo"
        ]
        
        # Try with JSON format if model supports it
        response_format = None
        if any(model in self.model for model in json_supported_models):
            response_format = {"type": "json_object"}
            # Add instruction to return JSON in the prompt
            enhanced_prompt = system_prompt + "\n\nIMPORTANT: You must respond with valid JSON only. Do not include any text outside of the JSON structure."
        else:
            # For models that don't support JSON mode, add explicit JSON instruction
            enhanced_prompt = system_prompt + "\n\nIMPORTANT: You must respond with valid JSON only. Do not include any markdown formatting, code blocks, or text outside of the JSON structure. Return only the JSON object."
        
        try:
            response_text = self.chat_completion(
                enhanced_prompt,
                user_message,
                response_format
            )
        except Exception as e:
            # If JSON format failed, try without it
            if response_format and "response_format" in str(e).lower():
                response_text = self.chat_completion(
                    enhanced_prompt,
                    user_message,
                    None
                )
            else:
                raise
        
        # Clean up response text (remove markdown code blocks if present)
        response_text = response_text.strip()
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        elif response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]
        response_text = response_text.strip()
        
        try:
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse JSON response: {str(e)}\nResponse was: {response_text[:200]}")

