import json
import os
from typing import List, Dict, Any, Optional
from langchain_core.tools import tool


@tool
def get_all_leads() -> str:
    """Retrieves all leads from the database."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "..", "data", "leads.json")
    
    try:
        with open(data_path, "r") as f:
            leads = json.load(f)
        
        if not leads:
            return "No leads found in the database."
        
        response_parts = [f"Total Leads: {len(leads)}\n"]
        
        for lead in leads:
            response_parts.append(f"Lead ID: {lead['lead_id']}")
            response_parts.append(f"  Name: {lead['name']}")
            response_parts.append(f"  Email: {lead['email']}")
            response_parts.append(f"  Phone: {lead['phone']}")
            response_parts.append(f"  Service Interested: {lead['service_interested']}")
            response_parts.append(f"  Status: {lead['status']}")
            response_parts.append(f"  Created Date: {lead['created_date']}")
            response_parts.append(f"  Notes: {lead['notes']}")
            response_parts.append("")
        
        return "\n".join(response_parts)
    
    except FileNotFoundError:
        return "Error: Leads data file not found."
    except json.JSONDecodeError:
        return "Error: Invalid JSON format in leads data."
    except Exception as e:
        return f"Error retrieving leads: {str(e)}"


@tool
def get_lead_by_id(lead_id: str) -> str:
    """Retrieves a specific lead by its ID."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "..", "data", "leads.json")
    
    try:
        with open(data_path, "r") as f:
            leads = json.load(f)
        
        for lead in leads:
            if lead['lead_id'].upper() == lead_id.upper():
                response_parts = [
                    f"Lead Details for {lead_id}:",
                    f"  Name: {lead['name']}",
                    f"  Email: {lead['email']}",
                    f"  Phone: {lead['phone']}",
                    f"  Service Interested: {lead['service_interested']}",
                    f"  Status: {lead['status']}",
                    f"  Created Date: {lead['created_date']}",
                    f"  Notes: {lead['notes']}"
                ]
                return "\n".join(response_parts)
        
        return f"Lead with ID '{lead_id}' not found."
    
    except Exception as e:
        return f"Error retrieving lead: {str(e)}"


@tool
def get_leads_by_service(service_name: str) -> str:
    """Retrieves all leads interested in a specific service."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "..", "data", "leads.json")
    
    try:
        with open(data_path, "r") as f:
            leads = json.load(f)
        
        service_name_lower = service_name.lower()
        matching_leads = [
            lead for lead in leads
            if service_name_lower in lead['service_interested'].lower()
        ]
        
        if not matching_leads:
            return f"No leads found for service '{service_name}'."
        
        response_parts = [f"Leads interested in '{service_name}': {len(matching_leads)}\n"]
        
        for lead in matching_leads:
            response_parts.append(f"Lead ID: {lead['lead_id']}")
            response_parts.append(f"  Name: {lead['name']}")
            response_parts.append(f"  Email: {lead['email']}")
            response_parts.append(f"  Status: {lead['status']}")
            response_parts.append("")
        
        return "\n".join(response_parts)
    
    except Exception as e:
        return f"Error retrieving leads by service: {str(e)}"


@tool
def get_leads_by_status(status: str) -> str:
    """Retrieves all leads with a specific status."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "..", "data", "leads.json")
    
    try:
        with open(data_path, "r") as f:
            leads = json.load(f)
        
        status_lower = status.lower()
        matching_leads = [
            lead for lead in leads
            if lead['status'].lower() == status_lower
        ]
        
        if not matching_leads:
            return f"No leads found with status '{status}'."
        
        response_parts = [f"Leads with status '{status}': {len(matching_leads)}\n"]
        
        for lead in matching_leads:
            response_parts.append(f"Lead ID: {lead['lead_id']}")
            response_parts.append(f"  Name: {lead['name']}")
            response_parts.append(f"  Email: {lead['email']}")
            response_parts.append(f"  Service: {lead['service_interested']}")
            response_parts.append("")
        
        return "\n".join(response_parts)
    
    except Exception as e:
        return f"Error retrieving leads by status: {str(e)}"
