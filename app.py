import streamlit as st
import os
from ai_engine import EmailAI
from database import EmailDatabase
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


def main():
    st.set_page_config(
        page_title="Email Writer AI",
        page_icon="📧",
        layout="wide"
    )
    
    st.title("📧 Email Writer AI")
    st.markdown("*Learn from your edits to write better emails*")
    
    # Initialize AI engine
    if 'ai_engine' not in st.session_state:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            st.error("Please set your OPENAI_API_KEY environment variable")
            st.stop()
        st.session_state.ai_engine = EmailAI(api_key)
    
    # Initialize database
    if 'db' not in st.session_state:
        st.session_state.db = EmailDatabase()
    
    # Sidebar for settings and stats
    with st.sidebar:
        st.header("Settings")
        
        # Tone selection
        tone = st.selectbox(
            "Email Tone",
            ["professional", "casual", "friendly", "formal", "urgent"],
            index=0
        )
        
        # Learning stats
        st.header("Learning Progress")
        stats = st.session_state.ai_engine.get_learning_stats()
        st.metric("Total Edits Learned", stats["total_edits"])
        
        if stats["recent_edits"]:
            st.subheader("Recent Edits")
            for edit in stats["recent_edits"][:3]:
                st.caption(f"Context: {edit[1][:50]}...")
        
        # Clear data option
        if st.button("Clear All Learning Data", type="secondary"):
            if st.session_state.db.get_all_edits():
                # In a real app, you'd want confirmation
                st.warning("This would clear all learning data. Implement confirmation in production.")
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📝 Email Context")
        
        # Email context input
        context = st.text_area(
            "What do you want to write about?",
            placeholder="e.g., Follow up on yesterday's meeting, request for project update, thank you note...",
            height=100
        )
        
        recipient = st.text_input(
            "Recipient (optional)",
            placeholder="e.g., john@company.com, team, manager..."
        )
        
        # Generate button
        if st.button("🤖 Generate Email", type="primary", disabled=not context.strip()):
            with st.spinner("Generating email..."):
                generated_email = st.session_state.ai_engine.generate_email(
                    context=context,
                    recipient=recipient,
                    tone=tone
                )
                st.session_state.generated_email = generated_email
                st.session_state.email_context = context
                st.session_state.email_recipient = recipient
    
    with col2:
        st.header("✏️ Edit & Save")
        
        if 'generated_email' in st.session_state:
            # Show generated email
            st.subheader("Generated Email:")
            st.text_area(
                "AI Generated",
                value=st.session_state.generated_email,
                height=200,
                disabled=True,
                key="generated_display"
            )
            
            # Editable version
            st.subheader("Your Edit:")
            edited_email = st.text_area(
                "Make your changes here",
                value=st.session_state.generated_email,
                height=200,
                key="editable_email"
            )
            
            # Save button
            col_save1, col_save2 = st.columns([1, 1])
            
            with col_save1:
                if st.button("💾 Save Edit", type="primary"):
                    if edited_email != st.session_state.generated_email:
                        # Save the edit for learning
                        email_id = st.session_state.ai_engine.save_edit(
                            context=st.session_state.email_context,
                            original_text=st.session_state.generated_email,
                            edited_text=edited_email
                        )
                        st.success(f"Edit saved! (ID: {email_id})")
                        st.rerun()
                    else:
                        st.info("No changes detected. Make some edits to save.")
            
            with col_save2:
                if st.button("🔄 Generate New"):
                    # Clear current email and generate new one
                    if 'generated_email' in st.session_state:
                        del st.session_state.generated_email
                    st.rerun()
            
            # Show differences
            if edited_email != st.session_state.generated_email:
                st.subheader("📊 Changes Made:")
                original_lines = st.session_state.generated_email.split('\n')
                edited_lines = edited_email.split('\n')
                
                changes = []
                for i, (orig, edit) in enumerate(zip(original_lines, edited_lines)):
                    if orig != edit:
                        changes.append(f"Line {i+1}: '{orig}' → '{edit}'")
                
                if changes:
                    for change in changes[:5]:  # Show first 5 changes
                        st.caption(change)
                    if len(changes) > 5:
                        st.caption(f"... and {len(changes) - 5} more changes")
        else:
            st.info("👈 Enter context and click 'Generate Email' to get started")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "**How it works:** The AI learns from your edits to improve future email generation. "
        "Each time you edit and save an email, it remembers your style preferences."
    )


if __name__ == "__main__":
    main()
