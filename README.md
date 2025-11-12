# Email Writer AI

A personalized email writing assistant that learns from your edits to improve future email generation.

## Features

- 🤖 AI-powered email generation using GPT-4o-mini
- 📚 Learns from your editing patterns using embedding-based similarity search
- 💾 Stores your preferences in SQLite database
- 🎨 Clean Streamlit interface for easy editing
- 💰 Cost-efficient (only ~$0.001-0.01 per email + $0.0001 per edit stored)

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up OpenAI API key:**
   ```bash
   export OPENAI_API_KEY="your_api_key_here"
   ```
   Or create a `.env` file with:
   ```
   OPENAI_API_KEY=your_api_key_here
   ```

3. **Run the app:**
   ```bash
   streamlit run app.py
   ```

## How It Works

1. **Generate:** Enter email context and let AI generate a draft
2. **Edit:** Make your changes to the generated email
3. **Save:** Save your edit to teach the AI your preferences
4. **Learn:** Future emails will be generated with your style in mind

The system uses embeddings to find similar past edits and incorporates them into the generation prompt, making each new email more aligned with your writing style.

## Files

- `app.py` - Streamlit web interface
- `ai_engine.py` - OpenAI integration and learning logic
- `database.py` - SQLite database with vector similarity search
- `requirements.txt` - Python dependencies
- `email_learning.db` - SQLite database (created automatically)

## Cost Breakdown

- **Email generation:** ~$0.001-0.01 per email (depending on length)
- **Embedding creation:** ~$0.0001 per edit stored
- **Total:** Very affordable for personal use