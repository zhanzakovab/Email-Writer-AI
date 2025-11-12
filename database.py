import sqlite3
import json
import numpy as np
from typing import List, Tuple, Optional
from datetime import datetime


class EmailDatabase:
    def __init__(self, db_path: str = "email_learning.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with the emails table"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create emails table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                context TEXT NOT NULL,
                original_text TEXT NOT NULL,
                edited_text TEXT NOT NULL,
                embedding BLOB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.commit()
        conn.close()
    
    def save_email_edit(self, context: str, original_text: str, edited_text: str, embedding: List[float]) -> int:
        """Save an email edit with its embedding"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Convert embedding to bytes for storage
        embedding_bytes = json.dumps(embedding).encode('utf-8')
        
        cursor.execute("""
            INSERT INTO emails (context, original_text, edited_text, embedding)
            VALUES (?, ?, ?, ?)
        """, (context, original_text, edited_text, embedding_bytes))
        
        email_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return email_id
    
    def get_similar_edits(self, query_embedding: List[float], limit: int = 5) -> List[Tuple[str, str, str, float]]:
        """Get similar edits based on embedding similarity"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all stored embeddings
        cursor.execute("SELECT id, context, original_text, edited_text, embedding FROM emails")
        rows = cursor.fetchall()
        
        if not rows:
            conn.close()
            return []
        
        similarities = []
        query_embedding = np.array(query_embedding)
        
        for row in rows:
            email_id, context, original_text, edited_text, embedding_bytes = row
            
            # Convert bytes back to embedding
            stored_embedding = json.loads(embedding_bytes.decode('utf-8'))
            stored_embedding = np.array(stored_embedding)
            
            # Calculate cosine similarity
            similarity = self._cosine_similarity(query_embedding, stored_embedding)
            similarities.append((context, original_text, edited_text, similarity))
        
        # Sort by similarity (descending) and return top results
        similarities.sort(key=lambda x: x[3], reverse=True)
        conn.close()
        
        return similarities[:limit]
    
    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors"""
        dot_product = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
        
        return dot_product / (norm_a * norm_b)
    
    def get_all_edits(self) -> List[Tuple[int, str, str, str, str]]:
        """Get all stored edits for debugging/analysis"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, context, original_text, edited_text, created_at 
            FROM emails 
            ORDER BY created_at DESC
        """)
        
        rows = cursor.fetchall()
        conn.close()
        
        return rows
    
    def delete_edit(self, email_id: int) -> bool:
        """Delete a specific edit by ID"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM emails WHERE id = ?", (email_id,))
        deleted = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return deleted


