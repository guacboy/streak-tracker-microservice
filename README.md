# Streak Tracker Microservice

## How to REQUEST Data (Update Streak)

### Method 1: Programmatic Submission

Write command data to `streak-command.json` in the microservice folder:

```python
import json
import os
from datetime import datetime

def update_streak():
    """
    Update streak by writing a command to the streak-command.json file in the microservice folder.
    """
    microservice_folder = "streak-tracker-microservice"
    command_file = os.path.join(microservice_folder, "streak-command.json")
    
    # create the folder if it doesn't exist
    os.makedirs(microservice_folder, exist_ok=True)
    
    # prepare command data
    command_data = {
        'command': 'update',
        'timestamp': datetime.now().isoformat()
    }
    
    # write command to file
    with open(command_file, 'w', encoding='utf-8') as f:
        json.dump(command_data, f, indent=2, ensure_ascii=False)
    
    print(f"command sent to: {command_file}")

# example usage
update_streak()
```

### Method 2: Manual File Editing

Manually edit the `streak-command.json` file to send commands:

```json
{
  "command": "update",
  "timestamp": "2024-12-01T14:30:22.123456"
}
```

### Available Commands

- `"update"` - Record a login and update streak
- `"get_info"` - Get current streak information
- `"shutdown"` - Stop the microservice

## How to RECEIVE Data (Access Streak Information)

### Starting the Microservice

1. Run the microservice:
   ```bash
   cd streak-tracker-microservice
   python tracker.py
   ```

2. The microservice will:
   - Start monitoring `streak-command.json` for new commands
   - Process each command (update streak, get info, shutdown)
   - Update streak data in `streak-data.json`
   - Write responses to `streak-response.json`
   - Display real-time updates in the console

### Reading Streak Information

```python
import json
import os

def get_streak_info():
    """
    Read streak information from the response file.
    """
    microservice_folder = "streak-tracker-microservice"
    response_file = os.path.join(microservice_folder, "streak-response.json")
    
    if os.path.exists(response_file):
        with open(response_file, 'r', encoding='utf-8') as f:
            response = json.load(f)
        
        if response.get('status') == 'success':
            return response.get('data', {})
        else:
            return {}
    else:
        return {}

def get_streak_message():
    """
    Get formatted streak message for display.
    """
    streak_data = get_streak_info()
    current_streak = streak_data.get('current_streak', 0)
    
    if current_streak == 0:
        return ""
    elif current_streak == 1:
        return "You are currently on a 1 day streak!"
    else:
        return f"You are currently on a {current_streak} days streak!"

# example usage
streak_message = get_streak_message()
if streak_message:
    print(streak_message)

streak_data = get_streak_info()
if streak_data:
    print(f"Current streak: {streak_data.get('current_streak')} days")
    print(f"Longest streak: {streak_data.get('longest_streak')} days")
    print(f"Total logins: {streak_data.get('total_logins')}")
```

## Using the Client Helper

For easier integration, use the provided client:

```python
from streak_tracker_microservice.client import update_streak, get_streak_message, is_service_running

# check if service is running
if is_service_running():
    print("Streak tracker service is active")
else:
    print("Warning: Streak tracker service is not running")

# update streak (call when app starts)
update_streak()

# get formatted streak message
streak_message = get_streak_message()
print(streak_message)
```

## Example Output

### Console Output (Microservice)
```
streak tracker service started...
listening for commands in: /path/to/streak-tracker-microservice/streak-command.json
processing command: update
```

### JSON Output (streak-data.json)
```json
{
  "current_streak": 5,
  "longest_streak": 10,
  "last_login_date": "2024-12-01",
  "total_logins": 25,
  "login_history": [
    {
      "date": "2024-12-01",
      "timestamp": "2024-12-01T14:30:22.123456"
    }
  ]
}
```

### Response Output (streak-response.json)
```json
{
  "status": "success",
  "data": {
    "current_streak": 5,
    "longest_streak": 10,
    "last_login_date": "2024-12-01",
    "total_logins": 25,
    "streak_broken": false,
    "streak_increased": true
  },
  "timestamp": "2024-12-01T14:30:25.123456"
}
```

## Integration with Main Application

1. **Start the microservice** in the background before running your main app
2. **Call `update_streak()`** when your application starts
3. **Call `get_streak_message()`** to get the formatted streak text
4. **Display the message** in your application's UI

```python
# in your main application
from streak_tracker_microservice.client import update_streak, get_streak_message

# update streak when app starts
update_streak()

# get and display streak message
streak_message = get_streak_message()
if streak_message:
    display_in_ui(streak_message)
```