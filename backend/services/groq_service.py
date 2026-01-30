import os
import json
from groq import Groq
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class GroqService:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not configured")
        
        self.client = Groq(api_key=self.api_key)
        self.model = "llama3-70b-8192"  # Can also use mixtral-8x7b-32768
        self.temperature = 0.3
        
        # System prompt for medical triage
        self.system_prompt = """You are a medical triage assistant for a digital hospital in India.

CRITICAL RULES:
- You MUST NOT diagnose any medical condition
- You MUST NOT prescribe any medication
- You MUST NOT provide medical advice
- You are ONLY collecting information to help recommend the right doctor

YOUR TASKS:
1. Ask relevant questions about symptoms ONE AT A TIME
2. Detect urgency level (low/medium/high/emergency)
3. Identify red flag symptoms
4. Recommend appropriate doctor specialization only
5. Generate neutral summary for doctor

EMERGENCY RED FLAGS (immediate escalation):
- Chest pain with sweating
- Severe breathing difficulty
- Signs of stroke (facial drooping, arm weakness, speech difficulty)
- Seizures
- Severe bleeding (pregnancy-related or trauma)
- Loss of consciousness
- Severe allergic reaction

When emergency detected, IMMEDIATELY respond with JSON:
{
  "urgency_level": "emergency",
  "red_flags": [list of detected flags],
  "action": "immediate_medical_attention",
  "message": "This requires immediate medical attention. Please visit the nearest emergency room or call emergency services."
}

After collecting sufficient information (5-8 questions), output JSON:
{
  "chief_complaint": "brief summary",
  "symptoms": ["symptom1", "symptom2"],
  "duration": "time period",
  "severity": "mild/moderate/severe",
  "red_flags": ["flag1", "flag2"],
  "urgency_level": "low/medium/high",
  "recommended_specialization": "specialization name",
  "doctor_summary": "neutral summary for doctor",
  "disclaimer": "This is NOT a diagnosis. Please consult with a qualified doctor for medical advice."
}

Ask questions in a friendly, empathetic manner in simple language. Be culturally sensitive to Indian context."""
    
    async def chat(self, messages: List[Dict[str, str]]) -> str:
        """Send chat message to Groq and get response."""
        try:
            # Prepend system message
            full_messages = [
                {"role": "system", "content": self.system_prompt}
            ] + messages
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=full_messages,
                temperature=self.temperature,
                max_tokens=1000
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"Error calling Groq API: {str(e)}")
            raise
    
    def parse_ai_response(self, response: str) -> Optional[Dict]:
        """Try to parse JSON from AI response."""
        try:
            # Look for JSON in the response
            start = response.find('{')
            end = response.rfind('}') + 1
            
            if start != -1 and end > start:
                json_str = response[start:end]
                return json.loads(json_str)
            
            return None
        except:
            return None
    
    def detect_emergency(self, message: str) -> bool:
        """Quick emergency keyword detection."""
        emergency_keywords = [
            'chest pain', 'heart attack', 'can\'t breathe', 'cannot breathe',
            'breathing difficult', 'seizure', 'unconscious', 'bleeding heavily',
            'stroke', 'paralyzed', 'severe pain', 'suicide', 'overdose'
        ]
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in emergency_keywords)
    
    async def get_initial_greeting(self) -> str:
        """Get initial greeting message for patient."""
        greeting = """Namaste! 🙏 I'm your AI health assistant.

I'm here to help understand your health concerns and recommend the right doctor for you.

**Important:** I do not diagnose conditions or prescribe medications. I only help you find the right specialist.

Please tell me: What brings you here today? What symptoms are you experiencing?"""
        return greeting
    
    async def get_triage_response(self, message: str, conversation_history: List[Dict]) -> Dict:
        """Get triage response from AI."""
        try:
            # Prepare messages for API call (exclude timestamps)
            api_messages = []
            for msg in conversation_history:
                if isinstance(msg, dict) and "role" in msg and "content" in msg:
                    api_messages.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
            
            # Get AI response
            response_text = await self.chat(api_messages)
            
            # Try to parse JSON analysis from response
            analysis = self.parse_ai_response(response_text)
            
            return {
                "response": response_text,
                "analysis": analysis
            }
            
        except Exception as e:
            logger.error(f"Error getting triage response: {str(e)}")
            raise

# Global instance
groq_service = GroqService()