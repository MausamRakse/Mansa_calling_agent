import requests
import json
import os

# Configuration
API_KEY = os.getenv("BOLNA_API_KEY", "bn-84ae6d0e2d90490d9677333a1e9f99ed")  # Replace with your actual API key
BASE_URL = "https://api.bolna.ai"

def create_agent():
    """Creates a new AI Receptionist agent."""
    
    url = f"{BASE_URL}/agent"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    # Define the agent's behavior and persona
    # NOTE: agent_name and agent_welcome_message must be at the ROOT level, not inside agent_config.
    payload = {
        "agent_config": {
            "agent_name": "AI Receptionist",
            "agent_welcome_message": "Hello! You've reached our office. I am the AI receptionist. How may I help you today?",
            "tasks": [
                {
                    "task_type": "conversation",
                    "tools_config": {
                        "llm": {
                            "model": "gpt-4o",
                            "provider": "openai",
                            "messages": [
                                {
                                    "role": "system",
                                    "content": "You are a professional AI receptionist. Answer calls warmly, provide office hours (9-5 M-F), take messages, and offer callback for complex queries. Keep responses concise."
                                }
                            ]
                        },
                        "synthesizer": {
                            "provider": "elevenlabs",
                            "provider_config": {
                                "voice": "rachel"
                            }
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
                }
            ]
        }
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        
        data = response.json()
        agent_id = data.get("agent_id")
        print(f"Success! Agent created with ID: {agent_id}")
        return agent_id

    except requests.exceptions.RequestException as e:
        print(f"Error creating agent: {e}")
        if response.text:
            try:
                import pprint
                pprint.pprint(response.json())
            except:
                print(f"Response details: {response.text}")
        return None

def assign_phone_number(agent_id, phone_number):
    """Assigns an inbound phone number to the agent."""
    
    url = f"{BASE_URL}/inbound/setup"
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "agent_id": agent_id,
        "phone_number": phone_number
    }
    
    try:
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        print(f"Success! Phone number {phone_number} assigned to agent {agent_id}.")
        
    except requests.exceptions.RequestException as e:
        print(f"Error assigning phone number: {e}")
        if response.text:
            print(f"Response details: {response.text}")

if __name__ == "__main__":
    if API_KEY == "YOUR_API_KEY_HERE":
        print("Please set your Bolna API Key in the script or environment variable 'BOLNA_API_KEY'.")
    else:
        print("Creating Receptionist Agent...")
        new_agent_id = create_agent()
        
        # Uncomment the lines below if you have a phone number to assign
        # my_phone_number = "+1234567890" 
        if new_agent_id:
            # assign_phone_number(new_agent_id, my_phone_number)
            
            # Immediately call the user
            print(f"Initiating call to +919770774461 with agent {new_agent_id}...")
            call_url = f"{BASE_URL}/call"
            call_payload = {
                "agent_id": new_agent_id,
                "recipient_phone_number": "+919770774461"
            }
            try:
                call_response = requests.post(call_url, headers=headers, json=call_payload)
                call_response.raise_for_status()
                print("Call initiated successfully!")
            except Exception as e:
                print(f"Failed to call: {e}")
                if 'call_response' in locals():
                     print(call_response.text)
