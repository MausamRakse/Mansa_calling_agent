import requests
import json
import os
import time

# Configuration
API_KEY = os.getenv("BOLNA_API_KEY", "bn-84ae6d0e2d90490d9677333a1e9f99ed") 
BASE_URL = "https://api.bolna.ai"

def create_temp_agent():
    print("Creating a temporary agent for this call...")
    url = f"{BASE_URL}/agent"
    headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
    }
    payload = {
        "agent_config": {
            "agent_name": "Outbound Caller",
            "agent_welcome_message": "Hello! I am a calling assistant from Mansa Infotech. I am calling to test your number.",
            "tasks": [{
                "task_type": "conversation",
                "tools_config": {
                    "llm": {
                        "model": "gpt-4o",
                        "provider": "openai",
                        "messages": [{"role": "system", "content": "You are a helpful assistant. Keep your responses short."}]
                    },
                    "synthesizer": {
                        "provider": "elevenlabs",
                        "voice": "21m00Tcm4TlvDq8ikWAM",
                        "language": "en"
                    },
                    "transcriber": {
                        "provider": "deepgram",
                        "model": "nova-2",
                        "language": "en",
                        "stream": True
                    }
                },
                "toolchain": {
                    "execution": "parallel",
                    "pipelines": [
                        ["transcriber", "llm", "synthesizer"]
                    ]
                }
            }]
        }
    }
    try:
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code != 201 and response.status_code != 200:
            print(f"Error {response.status_code}. See error_log.txt")
            with open("error_log.txt", "w") as f:
                f.write(response.text)
        response.raise_for_status()
        agent_data = response.json()
        agent_id = agent_data.get("agent_id")
        print(f"Agent created successfully: {agent_id}")
        return agent_id
    except Exception as e:
        print(f"Failed to create agent: {e}")
        return None

def make_outbound_call(agent_id, recipient_phone_number):
    """Initiates an outbound call using the specified agent."""
    
    url = f"{BASE_URL}/call"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "agent_id": agent_id,
        "recipient_phone_number": recipient_phone_number
    }
    
    try:
        print(f"Initiating call to {recipient_phone_number} with agent {agent_id}...")
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        
        data = response.json()
        print("Call initiated successfully!")
        print(json.dumps(data, indent=4))
        return data

    except requests.exceptions.RequestException as e:
        print(f"Error making call: {e}")
        if response.text:
            print(f"Response details: {response.text}")
        return None

if __name__ == "__main__":
    # 1. Use existing agent
    agent_id = "cbc08ce3-8f0b-4c4e-a8e3-b2418cad08c7"
    # agent_id = create_temp_agent()
    
    # 2. Make call
    if agent_id:
        recipient = "+919888174892" 
        make_outbound_call(agent_id, recipient)
