# controllerAgent.py
from inboxAgent import monitor_inbox
from wikiHCAgent import get_health_summary
from emailAgent import send_email_about_health

def execute_health_and_notify(df):
    """Perform health check and send email (normal workflow)."""
    print("\n🧾 Received patching schedule from email:")
    print(df.to_string(index=False))

    print("\n🤖 Controller: Starting Wikipedia Health Check...")
    report, summary = get_health_summary()

    print("\n🩺 Health Report:", report)
    print("\n🧠 AI Summary:", summary)

    print("\n📧 Controller: Sending summary email...")
    send_email_about_health(summary)

def orchestrate_agents():
    """Wait for inbox trigger, then run workflow."""
    print("🤝 Controller Agent: Waiting for trigger email ('Patching Servers')...")
    monitor_inbox(callback_fn=execute_health_and_notify, poll_interval=60)

if __name__ == "__main__":
    orchestrate_agents()
