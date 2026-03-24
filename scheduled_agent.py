#!/usr/bin/env python3
"""
Text Agent - Scheduled Tasks Version
Run automated tasks on a schedule (cron-like functionality)
"""

import datetime
import time
import logging
import signal
import sys
from typing import Callable, Optional

try:
    import schedule
except ImportError:
    print("Installing 'schedule' package is recommended for this module.")
    print("Run: pip install schedule")
    schedule = None

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduled_agent.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class ScheduledAgent:
    """Agent that runs tasks on a schedule."""
    
    def __init__(self):
        self.running = True
        self.tasks = []
        
        # Register signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        logger.info(f"Received signal {signum}, shutting down...")
        self.running = False
    
    def add_task(self, name: str, func: Callable, schedule_str: str = "every hour"):
        """Add a scheduled task."""
        self.tasks.append({
            'name': name,
            'func': func,
            'schedule': schedule_str
        })
        logger.info(f"Added task: {name} ({schedule_str})")
    
    # Built-in scheduled tasks
    def morning_briefing(self):
        """Morning briefing task."""
        now = datetime.datetime.now()
        logger.info(f"🌅 MORNING BRIEFING - {now.strftime('%A, %B %d, %Y')}")
        logger.info(f"   Current time: {now.strftime('%I:%M %p')}")
        # Add your custom logic here:
        # - Fetch weather
        # - Get calendar events
        # - Show daily tasks
        # - News headlines
        return {"status": "completed", "task": "morning_briefing"}
    
    def hourly_check(self):
        """Hourly status check."""
        logger.info("⏰ HOURLY CHECK - System status normal")
        # Add your custom logic here:
        # - Check system health
        # - Monitor resources
        # - Queue processing
        return {"status": "completed", "task": "hourly_check"}
    
    def evening_summary(self):
        """Evening summary task."""
        now = datetime.datetime.now()
        logger.info(f"🌙 EVENING SUMMARY - {now.strftime('%A, %B %d, %Y')}")
        # Add your custom logic here:
        # - Daily report
        # - Task completion summary
        # - Prepare for tomorrow
        return {"status": "completed", "task": "evening_summary"}
    
    def setup_schedule(self):
        """Set up the task schedule."""
        if schedule is None:
            logger.error("Schedule library not available. Install with: pip install schedule")
            return
        
        # Morning briefing at 8:00 AM
        schedule.every().day.at("08:00").do(self.morning_briefing)
        
        # Hourly checks
        schedule.every().hour.do(self.hourly_check)
        
        # Evening summary at 6:00 PM
        schedule.every().day.at("18:00").do(self.evening_summary)
        
        # Custom tasks can be added here:
        # schedule.every().monday.at("09:00").do(self.weekly_report)
        # schedule.every().friday.at("17:00").do(self.weekend_prep)
        
        logger.info("✅ Schedule configured:")
        for job in schedule.get_jobs():
            logger.info(f"   • {job}")
    
    def run(self):
        """Run the scheduled agent."""
        if schedule is None:
            logger.error("Cannot run: schedule library not installed")
            logger.info("Install with: pip install schedule")
            return
        
        logger.info("=" * 50)
        logger.info("🤖 Scheduled Agent Starting...")
        logger.info("=" * 50)
        
        self.setup_schedule()
        
        logger.info("Press Ctrl+C to stop.\n")
        
        while self.running:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
        
        logger.info("👋 Scheduled agent stopped.")


def main():
    """Main entry point."""
    if len(sys.argv) > 1:
        # Run a specific task immediately
        agent = ScheduledAgent()
        task_name = sys.argv[1].lower()
        
        if task_name == 'morning':
            result = agent.morning_briefing()
        elif task_name == 'hourly':
            result = agent.hourly_check()
        elif task_name == 'evening':
            result = agent.evening_summary()
        else:
            print(f"Unknown task: {task_name}")
            print("Available: morning, hourly, evening")
            sys.exit(1)
        
        print(f"Task completed: {result}")
    else:
        # Run scheduled mode
        agent = ScheduledAgent()
        agent.run()


if __name__ == '__main__':
    main()
