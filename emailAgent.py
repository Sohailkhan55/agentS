from phi.agent import Agent
from phi.tools.email import EmailTools
from phi.model.groq import Groq
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Define email credentials
receiver_email = "khansohail33624@gmail.com"
sender_email = "khansohail33624@gmail.com"
sender_name = "AgentS"
sender_passkey = os.getenv("GMAIL_APP_PASSWORD")  # pulled from .env

# Create the agent with Groq model and Email tool
agent = Agent(
    name="Email Agent",
    model=Groq(
        id="llama-3.3-70b-versatile",
        api_key=os.getenv("GROQ_API_KEY")
    ),
    tools=[
        EmailTools(
            receiver_email=receiver_email,
            sender_email=sender_email,
            sender_name=sender_name,
            sender_passkey=sender_passkey,
        )
    ],
    show_tool_calls=True,
    markdown=True,
    execute_tool_calls=True
)

# Ask it to send an email
# agent.print_response("Send a  email to the receiver GIVING 10 LINE INTRODUCTION ABOUT Kohli.", stream=True)

def send_email_about_health(report_summary: str):
    """Send health check summary email using the Email Agent."""
    message = f"""
    Hello,

    Here is the latest Wikipedia Health Check summary:

    {report_summary}

    Regards,
    AgentS Health Monitor
    """
    agent.print_response(
        f"Send an email with the following message:\n{message}", stream=True
    )

# For standalone testing
if __name__ == "__main__":
    send_email_about_health("This is a test message from Email Agent.")
