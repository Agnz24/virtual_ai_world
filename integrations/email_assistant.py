import smtplib
import imaplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
import sys
from datetime import datetime, timedelta
import schedule
import time
import threading
from typing import List, Dict, Optional
import logging
import re
from dotenv import load_dotenv
load_dotenv()

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.enhanced_agents import EnhancedAgentCoordinator

class EmailAssistant:
    """Advanced email integration with AI agents"""
    
    def __init__(self):
        # Email configuration
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', '587'))
        self.imap_server = os.getenv('IMAP_SERVER', 'imap.gmail.com')
        self.imap_port = int(os.getenv('IMAP_PORT', '993'))
        
        self.email_address = os.getenv('EMAIL_ADDRESS')
        self.email_password = os.getenv('EMAIL_PASSWORD')  # Use app password for Gmail
        
        # AI Coordinator
        self.coordinator = EnhancedAgentCoordinator()
        
        # Email templates
        self.templates = self._load_email_templates()
        
        # Logging
        self.logger = logging.getLogger("EmailAssistant")
        
        # Auto-processing settings
        self.auto_process = False
        self.processed_emails = set()
    
    def _load_email_templates(self) -> Dict[str, str]:
        """Load email templates"""
        return {
            "sales_follow_up": """
Subject: Following up on our conversation

Hi {name},

Thank you for your interest in our services. Based on our discussion about {topic}, I wanted to follow up with some additional information.

{ai_generated_content}

Best regards,
{sender_name}
            """,
            
            "customer_support": """
Subject: Re: {original_subject}

Hi {name},

Thank you for reaching out. I've analyzed your inquiry and here's how we can help:

{ai_generated_content}

If you need any clarification, please don't hesitate to ask.

Best regards,
Customer Success Team
            """,
            
            "meeting_summary": """
Subject: Meeting Summary - {meeting_topic}

Hi everyone,

Here's a summary of our meeting on {date}:

{ai_generated_content}

Next steps:
{next_steps}

Best regards,
{sender_name}
            """
        }
    
    def send_email(self, to_email: str, subject: str, body: str, 
                   attachments: List[str] = None, template: str = None) -> Dict:
        """Send email with optional AI enhancement"""
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Enhance content with AI if requested
            if template:
                enhanced_body = self._enhance_email_content(body, template, to_email)
                msg.attach(MIMEText(enhanced_body, 'plain'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            # Add attachments
            if attachments:
                for file_path in attachments:
                    if os.path.exists(file_path):
                        with open(file_path, "rb") as attachment:
                            part = MIMEBase('application', 'octet-stream')
                            part.set_payload(attachment.read())
                        
                        encoders.encode_base64(part)
                        part.add_header(
                            'Content-Disposition',
                            f'attachment; filename= {os.path.basename(file_path)}'
                        )
                        msg.attach(part)
            
            # Send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email_address, self.email_password)
            
            text = msg.as_string()
            server.sendmail(self.email_address, to_email, text)
            server.quit()
            
            self.logger.info(f"Email sent successfully to {to_email}")
            
            return {
                "success": True,
                "message": f"Email sent to {to_email}",
                "subject": subject
            }
            
        except Exception as e:
            self.logger.error(f"Failed to send email: {str(e)}")
            return {"error": str(e)}
    
    def _enhance_email_content(self, content: str, template: str, recipient: str) -> str:
        """Enhance email content using AI"""
        try:
            # Create enhancement prompt
            prompt = f"""
            Please enhance this email content for {template} purpose:
            
            Original content: {content}
            Recipient: {recipient}
            
            Make it professional, personalized, and effective while maintaining the original intent.
            """
            
            # Get AI enhancement
            result = self.coordinator.route_message(prompt)
            enhanced_content = result['response']
            
            # Log the enhancement
            self.coordinator.agents[result['agent']].vector_memory.add_memory(
                f"Enhanced email for {recipient}: {template}",
                "email_enhancement"
            )
            
            return enhanced_content
            
        except Exception as e:
            self.logger.error(f"Content enhancement failed: {str(e)}")
            return content  # Return original if enhancement fails
    
    def read_emails(self, folder: str = "INBOX", limit: int = 10) -> List[Dict]:
        """Read emails from specified folder"""
        try:
            # Connect to IMAP server
            mail = imaplib.IMAP4_SSL(self.imap_server, self.imap_port)
            mail.login(self.email_address, self.email_password)
            mail.select(folder)
            
            # Search for emails
            status, messages = mail.search(None, 'ALL')
            email_ids = messages[0].split()
            
            emails = []
            
            # Get recent emails (limited by limit parameter)
            for email_id in email_ids[-limit:]:
                status, msg_data = mail.fetch(email_id, '(RFC822)')
                
                # Parse email
                raw_email = msg_data[0][1]
                email_message = email.message_from_bytes(raw_email)
                
                # Extract email details
                email_info = {
                    "id": email_id.decode(),
                    "subject": email_message["Subject"],
                    "from": email_message["From"],
                    "to": email_message["To"],
                    "date": email_message["Date"],
                    "body": self._extract_email_body(email_message),
                    "processed": False
                }
                
                emails.append(email_info)
            
            mail.close()
            mail.logout()
            
            return emails
            
        except Exception as e:
            self.logger.error(f"Failed to read emails: {str(e)}")
            return []
    
    def _extract_email_body(self, email_message) -> str:
        """Extract body from email message"""
        body = ""
        
        if email_message.is_multipart():
            for part in email_message.walk():
                if part.get_content_type() == "text/plain":
                    body = part.get_payload(decode=True).decode()
                    break
        else:
            body = email_message.get_payload(decode=True).decode()
        
        return body
    
    def process_incoming_email(self, email_info: Dict) -> Dict:
        """Process incoming email with AI analysis"""
        try:
            subject = email_info.get("subject", "")
            body = email_info.get("body", "")
            sender = email_info.get("from", "")
            
            # Analyze email intent and route to appropriate agent
            analysis_prompt = f"""
            Analyze this incoming email and provide:
            1. Intent/purpose (sales inquiry, support request, meeting request, etc.)
            2. Priority level (high, medium, low)
            3. Suggested response approach
            4. Key information to extract
            
            Subject: {subject}
            From: {sender}
            Body: {body[:500]}...
            """
            
            result = self.coordinator.route_message(analysis_prompt)
            
            # Extract sender information
            sender_email = re.findall(r'[\w\.-]+@[\w\.-]+', sender)
            sender_email = sender_email[0] if sender_email else sender
            
            # Store interaction in appropriate agent's memory
            interaction_summary = f"Email from {sender_email}: {subject[:100]}"
            self.coordinator.agents[result['agent']].vector_memory.add_memory(
                interaction_summary,
                "email_interaction"
            )
            
            return {
                "success": True,
                "analysis": result['response'],
                "agent": result['agent'],
                "sender_email": sender_email,
                "priority": "medium",  # Default priority
                "suggestions": result['response']
            }
            
        except Exception as e:
            self.logger.error(f"Email processing failed: {str(e)}")
            return {"error": str(e)}
    
    def auto_respond_to_email(self, email_info: Dict, response_type: str = "acknowledge") -> Dict:
        """Automatically respond to email based on analysis"""
        try:
            # Process email first
            analysis = self.process_incoming_email(email_info)
            
            if not analysis.get("success"):
                return analysis
            
            sender_email = analysis["sender_email"]
            original_subject = email_info.get("subject", "")
            
            if response_type == "acknowledge":
                # Send acknowledgment
                response_prompt = f"""
                Generate a professional acknowledgment email for:
                Original subject: {original_subject}
                Sender: {sender_email}
                
                The response should:
                - Acknowledge receipt
                - Indicate we're reviewing their request
                - Provide expected response timeframe
                - Be professional and friendly
                """
                
            elif response_type == "full_response":
                # Generate full response
                response_prompt = f"""
                Generate a comprehensive response to this email:
                Subject: {original_subject}
                Body: {email_info.get('body', '')[:300]}...
                
                Provide helpful, professional response addressing their inquiry.
                """
            
            # Get AI-generated response
            result = self.coordinator.route_message(response_prompt)
            ai_response = result['response']
            
            # Send response
            response_subject = f"Re: {original_subject}"
            send_result = self.send_email(
                to_email=sender_email,
                subject=response_subject,
                body=ai_response
            )
            
            return {
                "success": True,
                "response_sent": send_result.get("success", False),
                "ai_agent": result['agent'],
                "response_content": ai_response[:200] + "..."
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def schedule_email(self, to_email: str, subject: str, body: str, 
                      send_time: datetime, template: str = None) -> Dict:
        """Schedule email to be sent at specific time"""
        try:
            def send_scheduled_email():
                return self.send_email(to_email, subject, body, template=template)
            
            # Schedule the email
            schedule.every().day.at(send_time.strftime("%H:%M")).do(send_scheduled_email)
            
            return {
                "success": True,
                "message": f"Email scheduled for {send_time}",
                "recipient": to_email
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def start_email_monitoring(self, check_interval: int = 300):
        """Start monitoring emails for auto-processing"""
        self.auto_process = True
        
        def monitor_emails():
            while self.auto_process:
                try:
                    # Check for new emails
                    emails = self.read_emails(limit=5)
                    
                    for email_info in emails:
                        email_id = email_info["id"]
                        
                        # Skip if already processed
                        if email_id in self.processed_emails:
                            continue
                        
                        # Process new email
                        self.logger.info(f"Processing new email: {email_info['subject']}")
                        
                        # Auto-acknowledge
                        response_result = self.auto_respond_to_email(email_info, "acknowledge")
                        
                        if response_result.get("success"):
                            self.logger.info(f"Auto-acknowledged email from {email_info['from']}")
                        
                        # Mark as processed
                        self.processed_emails.add(email_id)
                    
                    # Wait before next check
                    time.sleep(check_interval)
                    
                except Exception as e:
                    self.logger.error(f"Email monitoring error: {str(e)}")
                    time.sleep(60)  # Wait longer on error
        
        # Start monitoring in separate thread
        monitor_thread = threading.Thread(target=monitor_emails)
        monitor_thread.daemon = True
        monitor_thread.start()
        
        self.logger.info("Email monitoring started")
        return {"success": True, "message": "Email monitoring started"}
    
    def stop_email_monitoring(self):
        """Stop email monitoring"""
        self.auto_process = False
        self.logger.info("Email monitoring stopped")
        return {"success": True, "message": "Email monitoring stopped"}
    
    def generate_email_report(self) -> str:
        """Generate email activity report"""
        try:
            # Get recent email statistics
            emails = self.read_emails(limit=50)
            
            total_emails = len(emails)
            processed_count = len(self.processed_emails)
            
            # Analyze email patterns
            senders = {}
            subjects = []
            
            for email_info in emails:
                sender = email_info.get("from", "")
                subject = email_info.get("subject", "")
                
                senders[sender] = senders.get(sender, 0) + 1
                subjects.append(subject)
            
            # Generate report using AI
            report_prompt = f"""
            Generate an email activity report based on this data:
            
            Total emails: {total_emails}
            Processed emails: {processed_count}
            Top senders: {list(senders.items())[:5]}
            Recent subjects: {subjects[:10]}
            
            Include insights about email patterns, productivity, and recommendations.
            """
            
            result = self.coordinator.route_message(report_prompt)
            
            return result['response']
            
        except Exception as e:
            return f"Error generating report: {str(e)}"

# Email tool integration for agents
class EmailTool:
    """Email tool for AI agents"""
    
    def __init__(self):
        self.email_assistant = EmailAssistant()
    
    def execute(self, params: Dict) -> Dict:
        operation = params.get("operation")
        
        if operation == "send":
            return self.email_assistant.send_email(
                to_email=params.get("to_email"),
                subject=params.get("subject"),
                body=params.get("body"),
                template=params.get("template")
            )
        
        elif operation == "read":
            emails = self.email_assistant.read_emails(
                folder=params.get("folder", "INBOX"),
                limit=params.get("limit", 10)
            )
            return {"success": True, "emails": emails}
        
        elif operation == "analyze":
            email_info = params.get("email_info")
            if email_info:
                return self.email_assistant.process_incoming_email(email_info)
            else:
                return {"error": "No email_info provided"}
        
        elif operation == "auto_respond":
            email_info = params.get("email_info")
            response_type = params.get("response_type", "acknowledge")
            
            if email_info:
                return self.email_assistant.auto_respond_to_email(email_info, response_type)
            else:
                return {"error": "No email_info provided"}
        
        elif operation == "report":
            report = self.email_assistant.generate_email_report()
            return {"success": True, "report": report}
        
        return {"error": "Unknown email operation"}

if __name__ == "__main__":
    # Test email assistant
    print("📧 Testing Email Assistant")
    print("=" * 30)
    
    # Check environment variables
    required_vars = ['EMAIL_ADDRESS', 'EMAIL_PASSWORD']
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"❌ Missing environment variables: {missing_vars}")
        print("Please set EMAIL_ADDRESS and EMAIL_PASSWORD in your .env file")
    else:
        assistant = EmailAssistant()
        
        # Test email reading
        emails = assistant.read_emails(limit=3)
        print(f"✅ Found {len(emails)} emails")
        
        # Generate report
        report = assistant.generate_email_report()
        print(f"✅ Generated email report: {len(report)} characters")
        
        print("Email assistant test complete!")
