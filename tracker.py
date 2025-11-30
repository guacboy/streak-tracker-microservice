import json
import os
import time
from datetime import datetime, timedelta
from pathlib import Path
import sys

class StreakTracker:
    def __init__(self, data_file="streak-data.json", command_file="streak-command.json", response_file="streak-response.json"):
        """
        Initialize the streak tracker with data and communication files.
        """
        self.microservice_dir = Path(__file__).parent
        self.data_file = self.microservice_dir / data_file
        self.command_file = self.microservice_dir / command_file
        self.response_file = self.microservice_dir / response_file
        self.data = self._load_data()
        self.running = True
        
        # ensure communication files exist
        self._ensure_communication_files()
    
    def _ensure_communication_files(self):
        """
        Ensure communication files exist with proper structure.
        """
        if not self.command_file.exists():
            with open(self.command_file, 'w', encoding='utf-8') as f:
                json.dump({"command": "none", "timestamp": None}, f, indent=2)
        
        if not self.response_file.exists():
            with open(self.response_file, 'w', encoding='utf-8') as f:
                json.dump({"status": "ready", "data": None, "timestamp": None}, f, indent=2)
    
    def _load_data(self):
        """
        Load streak data from json file.
        """
        if self.data_file.exists():
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except (json.JSONDecodeError, Exception) as e:
                print(f"error loading streak data: {e}")
                return self._get_default_data()
        
        return self._get_default_data()
    
    def _get_default_data(self):
        """
        Return default data structure.
        """
        return {
            "current_streak": 0,
            "longest_streak": 0,
            "last_login_date": None,
            "total_logins": 0,
            "login_history": []
        }
    
    def _save_data(self):
        """
        Save streak data to json file.
        """
        try:
            # ensure directory exists
            self.microservice_dir.mkdir(exist_ok=True)
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"error saving streak data: {e}")
            return False
    
    def _read_command(self):
        """
        Read command from command file.
        """
        try:
            with open(self.command_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {"command": "none", "timestamp": None}
    
    def _write_response(self, status, data=None):
        """
        Write response to response file.
        """
        try:
            response = {
                "status": status,
                "data": data,
                "timestamp": datetime.now().isoformat()
            }
            with open(self.response_file, 'w', encoding='utf-8') as f:
                json.dump(response, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"error writing response: {e}")
            return False
    
    def _clear_command(self):
        """
        Clear the command file.
        """
        try:
            with open(self.command_file, 'w', encoding='utf-8') as f:
                json.dump({"command": "none", "timestamp": None}, f, indent=2)
            return True
        except:
            return False
    
    def record_login(self):
        """
        Record a user login and update streak accordingly.
        """
        today = datetime.now().date()
        today_str = today.isoformat()
        last_login_str = self.data.get("last_login_date")
        
        # initialize variables for tracking changes
        streak_broken = False
        streak_increased = False
        
        if last_login_str:
            try:
                last_login = datetime.fromisoformat(last_login_str).date()
                days_since_last_login = (today - last_login).days
                
                if days_since_last_login == 1:
                    # consecutive day - increase streak
                    self.data["current_streak"] += 1
                    streak_increased = True
                elif days_since_last_login > 1:
                    # streak broken - reset to 1
                    self.data["current_streak"] = 1
                    streak_broken = True
                # if days_since_last_login == 0, same day - don't change streak
            except:
                # if date parsing fails, treat as first login
                self.data["current_streak"] = 1
                streak_increased = True
        else:
            # first login - start streak
            self.data["current_streak"] = 1
            streak_increased = True
        
        # update longest streak if current streak is higher
        if self.data["current_streak"] > self.data["longest_streak"]:
            self.data["longest_streak"] = self.data["current_streak"]
        
        # update last login date
        self.data["last_login_date"] = today_str
        
        # update total logins
        self.data["total_logins"] += 1
        
        # add to login history (keep last 30 days)
        login_record = {
            "date": today_str,
            "timestamp": datetime.now().isoformat()
        }
        self.data["login_history"].append(login_record)
        
        # keep only last 30 days of history
        if len(self.data["login_history"]) > 30:
            self.data["login_history"] = self.data["login_history"][-30:]
        
        # save updated data
        self._save_data()
        
        return {
            "current_streak": self.data["current_streak"],
            "longest_streak": self.data["longest_streak"],
            "last_login_date": self.data["last_login_date"],
            "total_logins": self.data["total_logins"],
            "streak_broken": streak_broken,
            "streak_increased": streak_increased
        }
    
    def get_streak_info(self):
        """
        Get current streak information without recording a login.
        """
        return {
            "current_streak": self.data["current_streak"],
            "longest_streak": self.data["longest_streak"],
            "last_login_date": self.data["last_login_date"],
            "total_logins": self.data["total_logins"]
        }
    
    def process_command(self, command_data):
        """
        Process a command from the command file.
        """
        command = command_data.get("command", "none")
        
        if command == "update":
            result = self.record_login()
            self._write_response("success", result)
            return True
        elif command == "get_info":
            result = self.get_streak_info()
            self._write_response("success", result)
            return True
        elif command == "shutdown":
            self.running = False
            self._write_response("shutting_down")
            return True
        else:
            self._write_response("error", {"message": "unknown command"})
            return False
    
    def run_service(self):
        """
        Run the streak tracker as a background service.
        """
        print("streak tracker service started...")
        print(f"listening for commands in: {self.command_file}")
        
        last_command_time = None
        
        while self.running:
            try:
                # read command file
                command_data = self._read_command()
                command = command_data.get("command", "none")
                command_time = command_data.get("timestamp")
                
                # process command if it's new
                if command != "none" and command_time != last_command_time:
                    print(f"processing command: {command}")
                    self.process_command(command_data)
                    self._clear_command()
                    last_command_time = command_time
                
                # sleep to avoid excessive CPU usage
                time.sleep(1)
                
            except KeyboardInterrupt:
                print("\nshutting down streak tracker service...")
                self.running = False
            except Exception as e:
                print(f"error in service loop: {e}")
                time.sleep(5) # wait longer on error
        
        print("streak tracker service stopped.")

def main():
    """
    Main function to run the streak tracker service.
    """
    tracker = StreakTracker()
    tracker.run_service()

if __name__ == "__main__":
    main()