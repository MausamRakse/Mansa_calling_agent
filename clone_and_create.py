import requests
import json
import os

API_KEY = os.getenv("BOLNA_API_KEY", "bn-84ae6d0e2d90490d9677333a1e9f99ed") 
BASE_URL = "https://api.bolna.ai"
EXISTING_AGENT_ID = "55e02264-3959-4adb-a541-89a9f5138e2e"

def clone_and_create():
    # 1. Fetch existing valid config
    url = f"{BASE_URL}/agent/{EXISTING_AGENT_ID}"
    headers = {"Authorization": f"Bearer {API_KEY}"}
    
    try:
        print("Fetching existing agent config...")
        resp = requests.get(url, headers=headers)
        resp.raise_for_status()
        existing_agent = resp.json()
        
        # 2. Modify config
        # The GET response has "tasks", "agent_name" at root.
        # But POST expects "agent_config": { ... }
        
        new_payload = {
            "agent_config": {
                "agent_name": "Outbound_Caller",
                "agent_welcome_message": "Hello! Mansa Infotech calling.",
                "tasks": existing_agent["tasks"]
            },
            "agent_prompts": existing_agent.get("agent_prompts", {})
        }
        
        # Modify the prompt in the first task
        tasks = new_payload["agent_config"]["tasks"]
        if tasks:
            task = tasks[0]
            if "tools_config" in task and "llm_agent" in task["tools_config"]:
                llm = task["tools_config"]["llm_agent"]
                # Update messages
                llm["messages"] = [
                    {
                        "role": "system",
                        "content": "You are an outbound sales representative from Mansa Infotech. You are calling to introduce our new generative AI consulting services. Be professional, polite, and keep your responses short."
                    }
                ]
                print("Updated prompt.")
            else:
                print("Could not find llm_agent config to update.")
                
            # Remove any fields that might cause issues if copied directly (like IDs if they exist)
            # existing 'tasks' structure seems clean enough based on inspection
            
    except Exception as e:
        print(f"Error fetching/prepping: {e}")
        return

    # 3. Create new agent
    create_url = f"{BASE_URL}/v2/agent"
    create_headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    try:
        print("Creating new agent from clone...")
        resp = requests.post(create_url, headers=create_headers, json=new_payload)
        resp.raise_for_status()
        data = resp.json()
        print(f"Success! New Agent ID: {data.get('agent_id')}")
        
        # 4. Call
        trigger_call(data.get("agent_id"), "+919770774461")
        
    except Exception as e:
        print(f"Error creating: {e}")
        if 'resp' in locals():
            print(resp.text)

def trigger_call(agent_id, phone_number):
    url = f"{BASE_URL}/call"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "agent_id": agent_id,
        "recipient_phone_number": phone_number
    }
    try:
        print(f"Calling {phone_number}...")
        requests.post(url, headers=headers, json=payload)
        print("Call initiated.")
    except Exception as e:
        print(f"Error calling: {e}")

if __name__ == "__main__":
    clone_and_create()
