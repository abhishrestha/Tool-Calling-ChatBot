"""
Test script to verify chatbot functionality
"""

import os
from dotenv import load_dotenv
from chatbot import create_chatbot, chat_with_bot

load_dotenv()

def test_chatbot():
    print("Creating chatbot...")
    try:
        chatbot = create_chatbot()
        print("✓ Chatbot created successfully")
    except Exception as e:
        print(f"✗ Error creating chatbot: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("\nTesting simple query...")
    try:
        response = chat_with_bot(chatbot, "What is your company name?")
        print(f"✓ Response received: {response[:100]}...")
    except Exception as e:
        print(f"✗ Error in chat: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_chatbot()
