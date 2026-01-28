from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
from chatbot import create_chatbot, chat_with_bot
from langchain_core.messages import HumanMessage, AIMessage

load_dotenv()

app = FastAPI(title="Fly Your Tech Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

chatbot_app = None


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[ChatMessage]] = []


class ChatResponse(BaseModel):
    response: str
    tool_used: Optional[str] = None


def get_chatbot():
    global chatbot_app
    if chatbot_app is None:
        try:
            chatbot_app = create_chatbot()
        except ValueError as e:
            if "OPENAI_API_KEY" in str(e):
                raise HTTPException(
                    status_code=500,
                    detail="OpenAI API key not configured. Please set OPENAI_API_KEY environment variable."
                )
            raise
    return chatbot_app


@app.get("/")
def root():
    return {
        "message": "Fly Your Tech Chatbot API",
        "status": "running",
        "endpoints": {
            "/chat": "POST - Send a message to the chatbot",
            "/health": "GET - Health check"
        }
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/debug/chatbot")
def debug_chatbot():
    try:
        chatbot = get_chatbot()
        tools = chatbot.tools if hasattr(chatbot, 'tools') else "N/A"
        return {
            "status": "success",
            "chatbot_initialized": chatbot is not None,
            "message": "Chatbot is ready"
        }
    except Exception as e:
        import traceback
        return {
            "status": "error",
            "error": str(e),
            "traceback": traceback.format_exc()
        }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        chatbot = get_chatbot()
        
        conversation_history = []
        if request.conversation_history:
            for msg in request.conversation_history:
                if msg.role == "user":
                    conversation_history.append(HumanMessage(content=msg.content))
                elif msg.role == "assistant":
                    conversation_history.append(AIMessage(content=msg.content))
        
        response = chat_with_bot(chatbot, request.message, conversation_history)
        
        tool_used = None
        message_lower = request.message.lower()
        
        if any(keyword in message_lower for keyword in ["company", "service", "price", "address", "phone", "email", "tech"]):
            tool_used = "Knowledge Base Tool"
        elif any(keyword in message_lower for keyword in ["lead", "customer", "client", "prospect"]):
            tool_used = "Lead Management Tool"
        elif any(keyword in message_lower for keyword in ["schedule", "email", "meeting", "appointment", "send"]):
            tool_used = "Scheduling Tool"
        
        return ChatResponse(
            response=response,
            tool_used=tool_used
        )
    
    except Exception as e:
        import traceback
        error_detail = f"Error processing chat: {str(e)}"
        tb = traceback.format_exc()
        print("=" * 80)
        print("ERROR IN CHAT ENDPOINT:")
        print(tb)
        print("=" * 80)
        raise HTTPException(
            status_code=500, 
            detail=f"Error processing chat: {str(e)}. Check server logs for details."
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
