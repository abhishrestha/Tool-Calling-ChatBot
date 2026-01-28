import json
import os
from typing import Dict, Any
from langchain_core.tools import tool


@tool
def get_company_info(query: str) -> str:
    """Retrieves company information including name, address, contact details, services, and pricing."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "..", "data", "company.json")
    
    try:
        with open(data_path, "r") as f:
            company_data = json.load(f)
        
        response_parts = []
        
        response_parts.append(f"Company Name: {company_data['company_name']}")
        response_parts.append(f"Address: {company_data['address']}")
        response_parts.append(f"Phone: {company_data['phone_number']}")
        response_parts.append(f"Email: {company_data['email']}")
        
        response_parts.append("\nTech Services Offered:")
        for service in company_data['tech_services']:
            response_parts.append(
                f"  • {service['service_name']}: {service['description']} "
                f"(Starting at ${service['starting_price']:,})"
            )
        
        return "\n".join(response_parts)
    
    except FileNotFoundError:
        return "Error: Company data file not found."
    except json.JSONDecodeError:
        return "Error: Invalid JSON format in company data."
    except Exception as e:
        return f"Error retrieving company information: {str(e)}"


@tool
def get_service_pricing(service_name: str = None) -> str:
    """Retrieves pricing information for specific services or all services."""
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "..", "data", "company.json")
    
    try:
        with open(data_path, "r") as f:
            company_data = json.load(f)
        
        if service_name:
            service_name_lower = service_name.lower()
            for service in company_data['tech_services']:
                if service_name_lower in service['service_name'].lower():
                    return (
                        f"{service['service_name']}: "
                        f"${service['starting_price']:,} (Starting Price)\n"
                        f"Description: {service['description']}"
                    )
            return f"Service '{service_name}' not found."
        else:
            response_parts = ["Service Pricing:"]
            for service in company_data['tech_services']:
                response_parts.append(
                    f"  • {service['service_name']}: "
                    f"Starting at ${service['starting_price']:,}"
                )
            return "\n".join(response_parts)
    
    except Exception as e:
        return f"Error retrieving pricing: {str(e)}"
