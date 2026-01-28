"""
Chatbot with Tool Calling using LangChain and LangGraph
Compatible across LangGraph versions (no ToolNode, no tools_condition)
"""

import os
from typing import TypedDict, Annotated, Sequence
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_core.messages import (
    BaseMessage,
    HumanMessage,
    AIMessage,
    SystemMessage,
    ToolMessage,
)
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages

load_dotenv()

from tools.knowledge_base import get_company_info, get_service_pricing
from tools.leads import (
    get_all_leads,
    get_lead_by_id,
    get_leads_by_service,
    get_leads_by_status,
)
from tools.scheduler import (
    schedule_email,
    get_scheduled_emails,
    cancel_scheduled_email,
)

class ChatState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]


def create_llm():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not set")

    return ChatOpenAI(
        model="gpt-4o-mini",
        temperature=0.7,
        api_key=api_key,
    )


def bind_tools_manually(llm, tools):
    raise RuntimeError(
        "bind_tools() is not available in your langchain-openai version (0.0.2).\n"
        "Please update to langchain-openai >= 0.1.0:\n"
        "  pip install --upgrade 'langchain-openai>=0.1.0'\n"
        "Or update all dependencies:\n"
        "  pip install -r requirements.txt --upgrade"
    )


def get_all_tools():
    return [
        get_company_info,
        get_service_pricing,
        get_all_leads,
        get_lead_by_id,
        get_leads_by_service,
        get_leads_by_status,
        schedule_email,
        get_scheduled_emails,
        cancel_scheduled_email,
    ]


def route_to_tools(state: ChatState):
    last_message = state["messages"][-1]
    
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    
    return "end"


llm_with_tools = None
tool_map = {}


def agent_node(state: ChatState):
    global llm_with_tools
    messages = state["messages"]

    if len(messages) == 1 and isinstance(messages[0], HumanMessage):
        messages = [
            SystemMessage(
                content=(
                    "You are a professional assistant for Fly Your Tech.\n"
                    "You help with company info, pricing, leads, and email scheduling.\n"
                    "Use tools when required. Be concise and accurate."
                )
            )
        ] + messages

    if llm_with_tools is None:
        raise RuntimeError("Chatbot not initialized. Call create_chatbot() first.")

    response = llm_with_tools.invoke(messages)
    
    return {"messages": [response]}


def tools_node(state: ChatState):
    global tool_map
    last_message = state["messages"][-1]
    tool_messages = []

    if not hasattr(last_message, "tool_calls") or not last_message.tool_calls:
        return {"messages": []}

    print(f"DEBUG: Processing {len(last_message.tool_calls)} tool calls")
    
    for idx, tool_call in enumerate(last_message.tool_calls):
        try:
            if isinstance(tool_call, dict):
                tool_name = tool_call.get("name", "")
                tool_args = tool_call.get("args", {})
                tool_call_id = tool_call.get("id", f"call_{idx}")
            else:
                tool_name = getattr(tool_call, "name", "")
                tool_args = getattr(tool_call, "args", {})
                tool_call_id = getattr(tool_call, "id", f"call_{idx}")

            print(f"DEBUG: Tool call {idx}: name={tool_name}, id={tool_call_id}, args={tool_args}")

            if not tool_name:
                print(f"WARNING: Tool call {idx} has no name, skipping")
                continue

            if tool_name in tool_map:
                tool = tool_map[tool_name]
                try:
                    if tool_args:
                        result = tool.invoke(tool_args)
                    else:
                        result = tool.invoke({})
                    
                    print(f"DEBUG: Tool {tool_name} returned: {str(result)[:100]}...")
                    
                    try:
                        tool_msg = ToolMessage(
                            content=str(result),
                            tool_call_id=tool_call_id,
                        )
                    except TypeError:
                        tool_msg = ToolMessage(content=str(result))
                    
                    tool_messages.append(tool_msg)
                except Exception as e:
                    import traceback
                    error_msg = f"Error executing tool {tool_name}: {str(e)}"
                    print(f"Tool execution error: {traceback.format_exc()}")
                    try:
                        tool_msg = ToolMessage(
                            content=error_msg,
                            tool_call_id=tool_call_id,
                        )
                    except TypeError:
                        tool_msg = ToolMessage(content=error_msg)
                    tool_messages.append(tool_msg)
            else:
                error_msg = f"Tool '{tool_name}' not found. Available tools: {list(tool_map.keys())}"
                print(f"WARNING: {error_msg}")
                try:
                    tool_msg = ToolMessage(
                        content=error_msg,
                        tool_call_id=tool_call_id,
                    )
                except TypeError:
                    tool_msg = ToolMessage(content=error_msg)
                tool_messages.append(tool_msg)
        except Exception as e:
            import traceback
            print(f"Error processing tool call: {traceback.format_exc()}")
            try:
                tool_msg = ToolMessage(
                    content=f"Error processing tool call: {str(e)}",
                    tool_call_id=f"call_{idx}",
                )
            except TypeError:
                tool_msg = ToolMessage(content=f"Error processing tool call: {str(e)}")
            tool_messages.append(tool_msg)

    print(f"DEBUG: Returning {len(tool_messages)} tool messages")
    return {"messages": tool_messages}


def create_chatbot():
    global llm_with_tools, tool_map

    llm = create_llm()
    tools = get_all_tools()

    try:
        if hasattr(llm, 'bind_tools'):
            try:
                llm_with_tools = llm.bind_tools(tools)
                print("✓ Using bind_tools method")
            except NotImplementedError as e:
                print(f"✗ bind_tools raised NotImplementedError: {e}")
                raise RuntimeError(
                    "Your langchain-openai version (0.0.2) doesn't support bind_tools().\n"
                    "Please update:\n"
                    "  pip install --upgrade 'langchain-openai>=0.1.0'"
                ) from e
        else:
            raise RuntimeError(
                "bind_tools() method not available in your langchain-openai version.\n"
                "Please update:\n"
                "  pip install --upgrade 'langchain-openai>=0.1.0'"
            )
    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(
            f"Error binding tools: {e}\n"
            "This might be due to an outdated langchain-openai version.\n"
            "Try: pip install --upgrade 'langchain-openai>=0.1.0'"
        ) from e
    
    tool_map = {tool.name: tool for tool in tools}
    print(f"✓ Registered {len(tool_map)} tools: {list(tool_map.keys())}")

    workflow = StateGraph(ChatState)

    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tools_node)

    workflow.set_entry_point("agent")

    workflow.add_conditional_edges(
        "agent",
        route_to_tools,
        {
            "tools": "tools",
            "end": END,
        },
    )

    workflow.add_edge("tools", "agent")

    return workflow.compile()


def chat_with_bot(chatbot_app, user_message: str, conversation_history=None):
    try:
        messages = []

        if conversation_history:
            messages.extend(conversation_history)

        messages.append(HumanMessage(content=user_message))

        print(f"DEBUG: Invoking chatbot with {len(messages)} messages")
        
        result = chatbot_app.invoke(
            {"messages": messages},
            {"recursion_limit": 25},
        )

        print(f"DEBUG: Got result with {len(result.get('messages', []))} messages")

        if not result or "messages" not in result or not result["messages"]:
            return "I apologize, but I didn't receive a valid response. Please try again."

        last_message = result["messages"][-1]
        print(f"DEBUG: Last message type: {type(last_message).__name__}")

        if isinstance(last_message, AIMessage):
            content = last_message.content
            if content:
                return content
            else:
                return "I processed your request but didn't generate a response. Please try rephrasing your question."

        return str(last_message)
    
    except Exception as e:
        import traceback
        print(f"ERROR in chat_with_bot: {str(e)}")
        print(traceback.format_exc())
        raise
