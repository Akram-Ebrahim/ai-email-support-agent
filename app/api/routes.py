from fastapi import APIRouter, status, Request
from fastapi.responses import JSONResponse
from app.integrations.gmail.webhook import decode_notification
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/webhook")
async def email_webhook(request: Request):

    payload = await request.json()

    logger.info("Pub/Sub notification: %s", payload)

    try:

        notification = decode_notification(
            payload["message"]["data"]
        )

        history_id = notification["historyId"]

        results = request.app.state.agent_service.handle_gmail_notification(
            history_id=history_id
        )

        print("results:\n", results)

        return {
            "status": "processed",
            "history_id": history_id,
            "messages": len(results),
        }

    except Exception as e:

        logger.exception(
            "Failed to process Gmail notification"
        )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": str(e)
            }
        )

@router.post("/approval/{thread_id}")
def approve_email(request: Request, thread_id: str, approved: bool):

    result = request.app.state.agent_service.resume(
        thread_id=thread_id,
        approved=approved
    )

    if result["error"]:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "error": result["error"]
            }
        )


    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "status": "resumed",
            "thread_id": thread_id,
            "approved": approved,
            "result": result,
        }
    )
