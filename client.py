import json
import time
import os
from datetime import datetime
from pathlib import Path

class StreakClient:
    def __init__(self, command_file="streak-command.json", response_file="streak-response.json"):
        """
        Initialize the streak client with communication files.
        """
        self.microservice_dir = Path(__file__).parent
        self.command_file = self.microservice_dir / command_file
        self.response_file = self.microservice_dir / response_file
    
    def send_command(self, command, timeout=5):
        """
        Send a command to the streak tracker service.
        """
        try:
            # prepare command
            command_data = {
                "command": command,
                "timestamp": datetime.now().isoformat()
            }
            
            # write command file
            with open(self.command_file, 'w', encoding='utf-8') as f:
                json.dump(command_data, f, indent=2, ensure_ascii=False)
            
            # wait for response
            start_time = time.time()
            while time.time() - start_time < timeout:
                try:
                    with open(self.response_file, 'r', encoding='utf-8') as f:
                        response = json.load(f)
                    
                    # check if response is for our command
                    if response.get("timestamp") and response["timestamp"] >= command_data["timestamp"]:
                        return response
                
                except:
                    pass
                
                time.sleep(0.1) # short sleep between checks
            
            return {"status": "timeout", "data": None}
            
        except Exception as e:
            return {"status": "error", "data": {"message": str(e)}}
    
    def update_streak(self):
        """
        Send update command to streak tracker.
        """
        return self.send_command("update")
    
    def get_streak_info(self):
        """
        Send get_info command to streak tracker.
        """
        return self.send_command("get_info")
    
    def shutdown_service(self):
        """
        Send shutdown command to streak tracker.
        """
        return self.send_command("shutdown")

# utility functions for main application
def update_streak():
    """
    Update user streak by communicating with the background service.
    """
    client = StreakClient()
    response = client.update_streak()
    
    if response.get("status") == "success":
        return response.get("data", {})
    else:
        # fallback: create local tracker if service is not running
        from tracker import StreakTracker
        tracker = StreakTracker()
        return tracker.record_login()

def get_streak_message():
    """
    Get formatted streak message by communicating with the background service.
    """
    client = StreakClient()
    response = client.get_streak_info()
    
    if response.get("status") == "success":
        data = response.get("data", {})
    else:
        # fallback: read directly from data file
        data_file = Path(__file__).parent / "streak-data.json"
        if data_file.exists():
            try:
                with open(data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            except:
                data = {}
        else:
            data = {}
    
    current_streak = data.get('current_streak', 0)
    
    if current_streak == 0:
        return ""
    elif current_streak == 1:
        return "You are currently on a 1 day streak!"
    else:
        return f"You are currently on a {current_streak} days streak!"

def is_service_running():
    """
    Check if the streak tracker service is running.
    """
    client = StreakClient()
    response = client.get_streak_info()
    return response.get("status") == "success"