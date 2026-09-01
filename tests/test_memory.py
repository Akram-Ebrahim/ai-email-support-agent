from app.db.session import SessionLocal
from app.services.memory.service import MemoryService

# ------------------------------
# Get recent interactions
# ------------------------------
db = SessionLocal()

try:

    memory_service = MemoryService(db)

    interactions = memory_service.get_recent_interactions(
        "akramibrahem40@gmail.com"
    )

    if interactions:
        print("Interactions Result:")

        for interaction in interactions:
            print(f"* {interaction.created_at}: {interaction.thread_id}")

finally:
    db.close()


# # ------------------------------
# # Save interaction
# # ------------------------------

# db = SessionLocal()

# try:

#     memory_service = MemoryService(db)
    
#     interactions = memory_service.save_interaction(
#         thread_id="thread-123",
#         subject="Question about cancelling my order",
#         customer_email="akramibrahem40@gmail.com",
#         intent="ORDER",
#         summary="Hi, I just placed an order, but I changed my mind and would like to cancel it. Can I cancel my order before it is shipped? Thanks, John",
#         resolution="Yes, you can cancel your order before it is shipped. Please contact customer support as soon as possible so we can process the cancellation for you.",
#         open_issue=True,
#         important_facts="user need to cancel his order, it's seemed he is deal with us for the first time."
#     )

#     print("Interactions Result:")
#     print(interactions)
    
# finally:
#     db.close()
