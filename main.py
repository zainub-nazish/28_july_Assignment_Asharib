import asyncio
import json
from pydantic import BaseModel


# --- Context Model ---
class UserContext(BaseModel):
    name: str
    is_premium_user: bool
    issue_type: str = "general"


# --- Guardrail ---
def output_guardrail(response: str) -> str:
    if "sorry" in response.lower():
        return " Output blocked due to apology language."
    return response


# --- Tools ---
def pay_status():
    return " Payment status: Paid on 2nd August 2025."

def refund(is_premium_user: bool):
    if is_premium_user:
        return " Refund processed successfully."
    else:
        return " Refunds are available only for premium users."

def check_logs():
    return "🪵 System logs: All services running normally."

def restart_service(issue_type: str):
    if issue_type == "technical":
        return "Service has been restarted successfully."
    else:
        return " Cannot restart service for non-technical issues."

def faq_response():
    return "This is a general support system. Type 'billing', 'technical', or a general question to proceed."


# --- Agents ---
async def triage_agent(user_input: str, user_ctx: UserContext) -> str:
    lowered = user_input.lower()
    if "refund" in lowered or "payment" in lowered:
        user_ctx.issue_type = "billing"
    elif "service" in lowered or "restart" in lowered or "error" in lowered:
        user_ctx.issue_type = "technical"
    else:
        user_ctx.issue_type = "general"
    print(f" Triage Result: Issue type set to '{user_ctx.issue_type}'")
    return user_ctx.issue_type


async def billing_agent(user_input: str, ctx: UserContext):
    print(" Billing Agent Active")
    if "status" in user_input.lower():
        return output_guardrail(pay_status())
    elif "refund" in user_input.lower():
        return output_guardrail(refund(ctx.is_premium_user))
    else:
        return output_guardrail("Please specify if you want refund or payment status.")


async def technical_agent(user_input: str, ctx: UserContext):
    print(" Technical Agent Active")
    if "logs" in user_input.lower():
        return output_guardrail(check_logs())
    elif "restart" in user_input.lower():
        return output_guardrail(restart_service(ctx.issue_type))
    else:
        return output_guardrail("Please specify if you want to check logs or restart service.")


async def general_agent(user_input: str, ctx: UserContext):
    print(" General Agent Active")
    return output_guardrail(faq_response())


# --- Orchestrator ---
async def support_handler(user_input: str, ctx: UserContext):
    print(f"\n User: {user_input}")

    # Triage
    issue_type = await triage_agent(user_input, ctx)

    # Agent Handoff
    if issue_type == "billing":
        response = await billing_agent(user_input, ctx)
    elif issue_type == "technical":
        response = await technical_agent(user_input, ctx)
    else:
        response = await general_agent(user_input, ctx)

    print(f"\n Final Response: {response}")


# --- Main ---
async def main():
    print(" Support System Started")

    name = input("👤 Enter your name: ")
    premium_input = input(" Are you a premium user? (yes/no): ").lower()
    is_premium = premium_input in {"yes", "y"}

    ctx = UserContext(name=name, is_premium_user=is_premium)

    while True:
        user_input = input("\n Enter your query (or type 'exit' to quit):\n> ")
        if user_input.lower() in {"exit", "quit"}:
            print(" Exiting. Goodbye!")
            break
        await support_handler(user_input, ctx)


if __name__ == "__main__":
    asyncio.run(main())
