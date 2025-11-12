import os
from typing import List, Tuple, Optional
from openai import OpenAI
from database import EmailDatabase
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class EmailAI:
    def __init__(self, api_key: Optional[str] = None):
        """Initialize the AI engine with OpenAI client"""
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.db = EmailDatabase()
    
    def generate_email(self, context: str, recipient: str = "", tone: str = "professional") -> str:
        """Generate an email based on context and user's past editing patterns"""
        
        # Get similar past edits to learn from user's style
        similar_edits = self._get_relevant_edits(context)
        
        # Build the prompt with examples if available
        prompt = self._build_prompt(context, recipient, tone, similar_edits)
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are a helpful email writing assistant. Write clear, professional emails based on the user's context and style preferences."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"Error generating email: {str(e)}"
    
    def create_embedding(self, text: str) -> List[float]:
        """Create an embedding for the given text"""
        try:
            response = self.client.embeddings.create(
                model="text-embedding-3-small",
                input=text
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error creating embedding: {str(e)}")
            return []
    
    def save_edit(self, context: str, original_text: str, edited_text: str) -> int:
        """Save an email edit with its embedding for future learning"""
        
        # Create embedding from the context and the difference between original and edited
        diff_text = f"Context: {context}\nOriginal: {original_text}\nEdited: {edited_text}"
        embedding = self.create_embedding(diff_text)
        
        if embedding:
            return self.db.save_email_edit(context, original_text, edited_text, embedding)
        else:
            # Fallback: save without embedding
            return self.db.save_email_edit(context, original_text, edited_text, [])
    
    def _get_relevant_edits(self, context: str) -> List[Tuple[str, str, str, float]]:
        """Get relevant past edits based on context similarity"""
        
        # Create embedding for the current context
        context_embedding = self.create_embedding(context)
        
        if not context_embedding:
            return []
        
        # Get similar edits from database
        return self.db.get_similar_edits(context_embedding, limit=3)
    
    def _build_prompt(self, context: str, recipient: str, tone: str, similar_edits: List[Tuple[str, str, str, float]]) -> str:
        """Build the prompt with context and learning examples"""
        
        prompt_parts = [f"Write an email with the following context:\n{context}"]
        
        if recipient:
            prompt_parts.append(f"Recipient: {recipient}")
        
        if tone:
            prompt_parts.append(f"Tone: {tone}")
        
        # Add learning examples if available
        if similar_edits:
            prompt_parts.append("\nBased on these examples of how I typically edit emails:")
            
            for i, (edit_context, original, edited, similarity) in enumerate(similar_edits, 1):
                prompt_parts.append(f"\nExample {i} (Context: {edit_context}):")
                prompt_parts.append(f"Original: {original}")
                prompt_parts.append(f"My edit: {edited}")
        
        return "\n".join(prompt_parts)
    
    def get_learning_stats(self) -> dict:
        """Get statistics about the learning database"""
        all_edits = self.db.get_all_edits()
        
        return {
            "total_edits": len(all_edits),
            "recent_edits": all_edits[:5] if all_edits else []
        }
