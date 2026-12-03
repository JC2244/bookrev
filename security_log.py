import logging
import os

# Set up logging configuration
LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs") # Define the path to the logs directory
os.makedirs(LOG_DIR, exist_ok=True) # Create the logs directory if it doesn't exist

logger = logging.getLogger("security") # Create a logger for logging security-related events so security events are kept apart from flask's normal request logs
logger.setLevel(logging.INFO) # Record INFO and above so normal security events arent missed
file_handler = logging.FileHandler(os.path.join(LOG_DIR, "security.log"), encoding="utf-8") # Create a file handler for the security logs so it is never pushed to github
file_handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s")) # Set the log message format timestamps so incidents can be traced in order
logger.addHandler(file_handler) # Add the file handler to the logger

def log_event(event, level="INFO", **details):
    """Write one security event with optional details as a single line in logs"""
    parts = [event]
    for key, value in details.items():
        clean = str(value).replace("\n", " ").replace("\r", " ") # Remove line breaks so input cannot forge fake log lines
        parts.append(f"{key}={clean}") 
    message = " ".join(parts) # Create the final log message by joining the event and details
    if level == "WARNING":
        logger.warning(message) # Log the message at WARNING level
    else:
        logger.info(message) # Log the message at INFO level