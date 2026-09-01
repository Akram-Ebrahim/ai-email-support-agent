from langgraph.graph import START, END, StateGraph
from app.agent.state import EmailState
from app.agent.nodes import (
    read_email_node,
    classify_email_node,
    route_email_node,
    faq_node,
    order_node,
    general_node,
    load_memory_node,
    generate_reply_node,
    validate_reply_node,
    route_after_validation,
    approval_node,
    route_after_approve,
    send_email_node,
    extract_memory_node,
    error_node
)
from app.agent.context import AgentContext

def build_graph(checkpointer):

    graph = StateGraph(
        state_schema=EmailState,
        context_schema=AgentContext
    )

    graph.add_node("read_email", read_email_node)
    graph.add_node("classify", classify_email_node)
    graph.add_node("faq", faq_node)
    graph.add_node("order", order_node)
    graph.add_node("general", general_node)
    graph.add_node("load_memory", load_memory_node)
    graph.add_node("generate", generate_reply_node)
    graph.add_node("validate", validate_reply_node)
    graph.add_node("approve", approval_node)
    graph.add_node("send", send_email_node)
    graph.add_node("extract_memory", extract_memory_node)
    graph.add_node("error", error_node)

    graph.add_edge(START, "read_email")
    graph.add_edge("read_email", "classify")
    graph.add_conditional_edges(
        "classify",
        route_email_node,
        {
            "faq": "faq",
            "order": "order",
            "general": "general"
        }
    )
    graph.add_edge("faq", "load_memory")
    graph.add_edge("order", "load_memory")
    graph.add_edge("general", "load_memory")
    graph.add_edge("load_memory", "generate")
    graph.add_edge("generate", "validate")
    graph.add_conditional_edges(
        "validate",
        route_after_validation,
        {
            "approve": "approve",
            "regenerate": "generate",
            "error": "error",
        }
    )
    graph.add_conditional_edges(
        "approve",
        route_after_approve,
        {
            "send": "send",
            "end": END
        }
    )
    graph.add_edge("send", "extract_memory")
    graph.add_edge("extract_memory", END)
    graph.add_edge("error", END)

    return graph.compile(
        checkpointer=checkpointer
    )
