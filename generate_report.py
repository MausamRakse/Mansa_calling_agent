import requests
import json
import os
from fpdf import FPDF
from datetime import datetime

# Configuration
API_KEY = os.getenv("BOLNA_API_KEY", "bn-84ae6d0e2d90490d9677333a1e9f99ed") 
BASE_URL = "https://api.bolna.ai"
AGENT_ID = "cbc08ce3-8f0b-4c4e-a8e3-b2418cad08c7"

def get_all_executions(agent_id):
    """Fetches all executions for the given agent."""
    url = f"{BASE_URL}/agent/{agent_id}/executions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    print(f"Fetching all executions from {url}...")
    try:
        response = requests.get(url, headers=headers)
        if response.status_code == 200:
             executions = response.json()
             if isinstance(executions, list):
                return executions
             elif isinstance(executions, dict) and "items" in executions:
                 return executions["items"]
             else:
                 return []
        else:
            print(f"Failed with {response.status_code}: {response.text}")
            return []
    except Exception as e:
        print(f"Error fetching executions: {e}")
        return []

def get_execution_details(execution_id):
    """Fetches full details for a specific execution."""
    url = f"{BASE_URL}/execution/{execution_id}"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.get(url, headers=headers)
        if response.status_code != 200:
            return None
        return response.json()
    except Exception as e:
        print(f"Error fetching details for {execution_id}: {e}")
        return None

def sanitize_text(text):
    """Replaces non-ASCII characters."""
    if not isinstance(text, str):
        return str(text)
    return text.encode('latin-1', 'replace').decode('latin-1')

def add_execution_to_pdf(pdf, execution_data, index, total):
    """Adds a single execution's details to the PDF."""
    pdf.add_page()
    
    # Header
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(0, 10, txt=f"Call Report {index}/{total}", ln=1, align='C')
    pdf.ln(5)
    
    pdf.set_font("Arial", size=12)
    
    # Basic Info
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(40, 10, "Execution ID:")
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, sanitize_text(execution_data.get("id") or execution_data.get("execution_id")), ln=1)
    
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(40, 10, "Date:")
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, sanitize_text(execution_data.get("created_at", "N/A")), ln=1)

    pdf.set_font("Arial", 'B', 12)
    pdf.cell(40, 10, "Status:")
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, sanitize_text(execution_data.get("status")), ln=1)

    pdf.set_font("Arial", 'B', 12)
    pdf.cell(40, 10, "Duration:")
    pdf.set_font("Arial", size=12)
    pdf.cell(0, 10, f"{execution_data.get('conversation_time', 'N/A')} seconds", ln=1)

    # Transcript
    pdf.ln(5)
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "Transcript", ln=1)
    pdf.set_font("Arial", size=11)
    
    transcript = execution_data.get("transcript")
    if transcript:
        if isinstance(transcript, list):
            for entry in transcript:
                speaker = entry.get("role", "Unknown")
                text = entry.get("content", "") or entry.get("message", "")
                pdf.set_font("Arial", 'B', 11)
                pdf.write(5, f"{sanitize_text(speaker)}: ")
                pdf.set_font("Arial", size=11)
                pdf.write(5, f"{sanitize_text(text)}\n\n")
        else:
             pdf.multi_cell(0, 5, sanitize_text(str(transcript)))
    else:
        pdf.cell(0, 10, "No transcript available.", ln=1)

def generate_full_report():
    executions = get_all_executions(AGENT_ID)
    if not executions:
        print("No executions found.")
        return

    print(f"Found {len(executions)} executions. Generating report...")
    
    pdf = FPDF()
    
    # Title Page
    pdf.add_page()
    pdf.set_font("Arial", 'B', 24)
    pdf.cell(0, 60, txt="Bolna Agent Call Logs", ln=1, align='C')
    pdf.set_font("Arial", size=14)
    pdf.cell(0, 10, txt=f"Agent ID: {AGENT_ID}", ln=1, align='C')
    pdf.cell(0, 10, txt=f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=1, align='C')
    pdf.cell(0, 10, txt=f"Total Calls: {len(executions)}", ln=1, align='C')

    # Process executions (newest first usually, but lets just iterate)
    for i, exc in enumerate(executions, 1):
        exec_id = exc.get("id") or exc.get("execution_id")
        print(f"Processing {i}/{len(executions)}: {exec_id}")
        
        # Get full details if transcript is missing in summary
        details = exc
        if "transcript" not in exc:
             full_details = get_execution_details(exec_id)
             if full_details:
                 details = full_details
        
        add_execution_to_pdf(pdf, details, i, len(executions))
    
    filename = "all_calls_report.pdf"
    pdf.output(filename)
    print(f"Success! Report saved to {filename}")

if __name__ == "__main__":
    generate_full_report()
