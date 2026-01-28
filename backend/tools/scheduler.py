from datetime import datetime, timedelta
from typing import Dict, Any, Optional
from langchain_core.tools import tool
import json
import os


_scheduled_emails = []


@tool
def schedule_email(
    recipient_email: str,
    subject: str,
    message: str,
    scheduled_date: Optional[str] = None,
    scheduled_time: Optional[str] = None
) -> str:
    """Schedules an email to be sent at a specific date and time."""
    try:
        if scheduled_date:
            try:
                schedule_datetime = datetime.strptime(scheduled_date, "%Y-%m-%d")
            except ValueError:
                return "Error: Invalid date format. Please use YYYY-MM-DD format."
        else:
            schedule_datetime = datetime.now() + timedelta(days=1)
        
        if scheduled_time:
            try:
                time_parts = scheduled_time.split(":")
                schedule_datetime = schedule_datetime.replace(
                    hour=int(time_parts[0]),
                    minute=int(time_parts[1]) if len(time_parts) > 1 else 0
                )
            except (ValueError, IndexError):
                return "Error: Invalid time format. Please use HH:MM format (24-hour)."
        else:
            schedule_datetime = schedule_datetime.replace(hour=9, minute=0)
        
        if schedule_datetime < datetime.now():
            return "Error: Cannot schedule email in the past. Please provide a future date and time."
        
        email_id = f"EMAIL_{len(_scheduled_emails) + 1:03d}"
        email_record = {
            "email_id": email_id,
            "recipient_email": recipient_email,
            "subject": subject,
            "message": message,
            "scheduled_datetime": schedule_datetime.isoformat(),
            "status": "scheduled",
            "created_at": datetime.now().isoformat()
        }
        
        _scheduled_emails.append(email_record)
        
        return (
            f"Email scheduled successfully!\n"
            f"Email ID: {email_id}\n"
            f"Recipient: {recipient_email}\n"
            f"Subject: {subject}\n"
            f"Scheduled for: {schedule_datetime.strftime('%Y-%m-%d %H:%M')}\n"
            f"Status: Scheduled"
        )
    
    except Exception as e:
        return f"Error scheduling email: {str(e)}"


@tool
def get_scheduled_emails(recipient_email: Optional[str] = None) -> str:
    """Retrieves scheduled emails, optionally filtered by recipient."""
    try:
        if recipient_email:
            filtered_emails = [
                email for email in _scheduled_emails
                if email['recipient_email'].lower() == recipient_email.lower()
            ]
        else:
            filtered_emails = _scheduled_emails
        
        if not filtered_emails:
            if recipient_email:
                return f"No scheduled emails found for {recipient_email}."
            return "No scheduled emails found."
        
        response_parts = [f"Scheduled Emails: {len(filtered_emails)}\n"]
        
        for email in filtered_emails:
            scheduled_dt = datetime.fromisoformat(email['scheduled_datetime'])
            response_parts.append(f"Email ID: {email['email_id']}")
            response_parts.append(f"  Recipient: {email['recipient_email']}")
            response_parts.append(f"  Subject: {email['subject']}")
            response_parts.append(f"  Scheduled: {scheduled_dt.strftime('%Y-%m-%d %H:%M')}")
            response_parts.append(f"  Status: {email['status']}")
            response_parts.append("")
        
        return "\n".join(response_parts)
    
    except Exception as e:
        return f"Error retrieving scheduled emails: {str(e)}"


@tool
def cancel_scheduled_email(email_id: str) -> str:
    """Cancels a scheduled email."""
    try:
        for email in _scheduled_emails:
            if email['email_id'].upper() == email_id.upper():
                email['status'] = 'cancelled'
                return f"Email {email_id} has been cancelled successfully."
        
        return f"Email with ID '{email_id}' not found."
    
    except Exception as e:
        return f"Error cancelling email: {str(e)}"
