from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.tools import tool
import yfinance as yf
from forex_python.converter import CurrencyRates
import os

load_dotenv()

class State(TypedDict):
    conversation_id: str
    response: str
    messages: Annotated[list, add_messages]

# from IPython.display import display, Image
# display(Image(graph.get_graph().draw_mermaid_png()))

# state = None
# while True:
#     in_message = input("You: ")
#     if in_message.lower() in ["exit", "quit"]:
#         break
#     if state is None:
#         state: State = {
#             "messages": [{"role": "user", "content": in_message}]
#         }
#     else:
#         state["messages"].append({"role": "user", "content": in_message})

#     state = graph.invoke(state)
#     print("Bot:", state["messages"][-1].content)

@tool
def get_stock_price(symbol: str) -> str:
    """Get the current stock price for a given symbol."""
    ticker = yf.Ticker(symbol)
    price = ticker.info.get("currentPrice", "N/A")
    return f"The current price of {symbol} is {price}."

@tool
def convert_currency(amount: float | int, from_currency: str, to_currency: str) -> float | int:
    """Convert amount from one currency to another."""
    converter = CurrencyRates()
    return converter.convert(from_currency.upper(), to_currency.upper(), amount)

tools = [get_stock_price, convert_currency]
llm = ChatGoogleGenerativeAI(google_api_key=os.getenv("GOOGLE_API_KEY"), model="gemini-flash-latest")
llm_with_tools = llm.bind_tools(tools)

def chatbot(state: State):
    return {"messages": [llm_with_tools.invoke(state["messages"])]}

builder = StateGraph(State)
builder.add_node(chatbot)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "chatbot")
builder.add_conditional_edges("chatbot", tools_condition)
builder.add_edge("tools", END)

graph = builder.compile()
# messages = [{"role": "user", "content": "Who walked on the moon first? Print only the name."}]
# response = graph.invoke({"messages": messages})

# state = graph.invoke({"messages": [{"role": "user", "content": "What is the stock price of AAPL?"}]})
# print(state["messages"][-1].content)
# print(state)

state = None
while True:
    in_message = input("You: ")
    if in_message.lower() in ["exit", "quit"]:
        break
    if state is None:
        state: State = {
            "messages": [{"role": "user", "content": in_message}]
        }

    else:
        state["messages"].append({"role": "user", "content": in_message})
    state = graph.invoke(state)
    print("Bot:", state["messages"][-1].content)