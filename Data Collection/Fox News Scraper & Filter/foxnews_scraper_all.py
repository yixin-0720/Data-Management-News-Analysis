'''
Author: Yixin Ding

Summary: This script uses the ScrapeStorm API to automate web scraping of Fox News across multiple sections 
(politics, us, world, opinion, business, science, tech，media). It implements a template-based approach where 
a base Fox News scraping task is duplicated for each section. The script handles task management, 
monitors execution status, and processes sections sequentially with appropriate error handling and timeout mechanisms.

Reference: https://www.scrapestorm.com/

No AI assistance was used in the creation of this script.
'''
import requests
import time
import json
import os
from datetime import datetime

### ScrapeStorm: AI-Powered Visual Web Scraping Tool ###
# We will use the ScrapeStorm API to automate the scraping process for Fox News.  
# ScrapeStorm API configuration
API_HOST = "10.150.15.94"   
API_PORT = "80"          
BASE_URL = f"http://{API_HOST}:{API_PORT}/rest/v1"

# Fox News sections to scrape
FOX_NEWS_SECTIONS = [
    {"name": "politics", "url": "https://www.foxnews.com/politics"},
    {"name": "us", "url": "https://www.foxnews.com/us"},
    {"name": "world", "url": "https://www.foxnews.com/world"},
    {"name": "opinion", "url": "https://www.foxnews.com/opinion"},
    {"name": "business", "url": "https://www.foxnews.com/business"},
    {"name": "science", "url": "https://www.foxnews.com/science"},
    {"name": "tech", "url": "https://www.foxnews.com/tech"}
    {"name": "media", "url": "https://www.foxnews.com/media"} 
]

# Make API request
def make_api_request(endpoint, method="GET", params=None):
    """
    Make a request to the ScrapeStorm API
    """
    url = f"{BASE_URL}/{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, params=params)
        elif method == "POST":
            response = requests.post(url, json=params)
        else:
            raise ValueError(f"Unsupported method: {method}")
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"API request error: {e}")
        return {"code": -1, "msg": str(e)}

# Load all scraping tasks
def load_tasks():
    """
    Load all scraping tasks (recommended before other operations)
    """
    print("Loading all scraping tasks...")
    return make_api_request("task/load")

# Get list of all tasks
def get_task_list():
    """
    Get a list of all tasks
    """
    print("Getting task list...")
    response = make_api_request("task/list")
    
    if response["code"] == 0:
        print(f"Found {len(response.get('list', []))} tasks")
        return response.get("list", [])
    else:
        print(f"Failed to get task list: {response['msg']}")
        return []

# Get task status
def get_task_status(task_id):
    """
    Get the status of a specific task
    """
    response = make_api_request(f"task/{task_id}/status")
    
    if response["code"] == 0:
        return response.get("status")
    else:
        print(f"Failed to get task status: {response['msg']}")
        return None

# Start a task
def start_task(task_id):
    """
    Start a specific task
    """
    print(f"Starting task {task_id}...")
    response = make_api_request(f"task/{task_id}/start")
    
    if response["code"] == 0:
        print(f"Successfully started task {task_id}")
        return True
    else:
        print(f"Failed to start task {task_id}: {response['msg']}")
        return False

# Stop a task
def stop_task(task_id):
    """
    Stop a specific task
    """
    print(f"Stopping task {task_id}...")
    response = make_api_request(f"task/{task_id}/stop")
    
    if response["code"] == 0:
        print(f"Successfully stopped task {task_id}")
        return True
    else:
        print(f"Failed to stop task {task_id}: {response['msg']}")
        return False

# Clear task data
def clear_task_data(task_id):
    """
    Clear data for a specific task
    """
    print(f"Clearing data for task {task_id}...")
    response = make_api_request(f"task/{task_id}/data/clear")
    
    if response["code"] == 0:
        print(f"Successfully cleared data for task {task_id}")
        return True
    else:
        print(f"Failed to clear data for task {task_id}: {response['msg']}")
        return False

# Copy a task
def copy_task(task_id, new_name=None):
    """
    Create a copy of a task
    """
    params = {}
    if new_name:
        params["name"] = new_name
    
    print(f"Copying task {task_id}...")
    response = make_api_request(f"task/{task_id}/copy", params=params)
    
    if response["code"] == 0:
        print(f"Successfully copied task {task_id}")
        return True
    else:
        print(f"Failed to copy task {task_id}: {response['msg']}")
        return False

# Find task by name
def find_task_by_name(task_list, name):
    """
    Find a task in the task list by name
    """
    for task in task_list:
        if task["name"] == name:
            return task
    return None

# Wait for task to complete
def wait_for_task_completion(task_id, check_interval=10, timeout=None):
    """
    Wait for a task to complete
    
    Parameters:
    - task_id: The ID of the task to monitor
    - check_interval: How often to check the status (in seconds)
    - timeout: Maximum time to wait (in seconds), None for no timeout
    
    Returns:
    - True if task completed, False if timed out or error
    """
    print(f"Waiting for task {task_id} to complete...")
    start_time = time.time()
    
    while True:
        status = get_task_status(task_id)
        
        if status == "SLEEPING":
            print(f"Task {task_id} completed!")
            return True
        
        if status == "ERROR":
            print(f"Task {task_id} encountered an error.")
            return False
        
        if timeout and time.time() - start_time > timeout:
            print(f"Timeout waiting for task {task_id} to complete.")
            return False
        
        print(f"Task {task_id} is still running (status: {status}). Checking again in {check_interval} seconds...")
        time.sleep(check_interval)

# Main function to automate Fox News scraping
def main():
    # Step 1: Load all tasks
    load_result = load_tasks()
    if load_result["code"] != 0:
        print(f"Failed to load tasks: {load_result['msg']}")
        return
    
    # Step 2: Get list of tasks
    tasks = get_task_list()
    
    # Step 3: Find or create template task for Fox News
    # Note: You need to have created at least one Fox News scraping task manually
    # that will serve as a template for the other sections
    template_task_name = "FoxNews_Template"  # Replace with your template task name
    template_task = find_task_by_name(tasks, template_task_name)
    
    if not template_task:
        print(f"Template task '{template_task_name}' not found. Please create it manually first.")
        return
    
    template_task_id = template_task["task_id"]
    print(f"Found template task: {template_task_name} (ID: {template_task_id})")
    
    # Step 4: Process each Fox News section
    for section in FOX_NEWS_SECTIONS:
        section_name = section["name"]
        task_name = f"FoxNews_{section_name}_{datetime.now().strftime('%Y%m%d')}"
        
        # Check if task already exists
        existing_task = find_task_by_name(tasks, task_name)
        if existing_task:
            print(f"Task for {section_name} already exists with ID: {existing_task['task_id']}")
            task_id = existing_task["task_id"]
            
            # Clear previous data if exists
            clear_task_data(task_id)
        else:
            # Copy the template task
            print(f"Creating new task for {section_name}...")
            copy_task(template_task_id, task_name)
            
            # Refresh the task list to get the new task ID
            tasks = get_task_list()
            new_task = find_task_by_name(tasks, task_name)
            
            if not new_task:
                print(f"Failed to create task for {section_name}")
                continue
                
            task_id = new_task["task_id"]
            print(f"Created new task for {section_name} with ID: {task_id}")
        
        # Start the task
        if start_task(task_id):
            # Wait for task to complete or timeout after 30 minutes
            if wait_for_task_completion(task_id, check_interval=15, timeout=1800):
                print(f"Successfully completed scraping for {section_name}")
            else:
                print(f"Scraping for {section_name} did not complete successfully")
                stop_task(task_id)  # Force stop if timed out
        
        # Add delay between sections
        print("Waiting 10 seconds before processing next section...")
        time.sleep(10)
    
    print("All Fox News sections processed!")

if __name__ == "__main__":
    main()
