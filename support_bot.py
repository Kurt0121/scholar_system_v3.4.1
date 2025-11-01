"""
Scholar ng Bayan Support Bot
AI-powered support assistant for common queries
"""

import re
from datetime import datetime

class SupportBot:
    """Simple rule-based chatbot for Scholar ng Bayan system support"""
    
    def __init__(self):
        self.knowledge_base = {
            'application': {
                'keywords': ['apply', 'application', 'submit', 'how to apply', 'requirements', 'documents'],
                'responses': [
                    "To apply for scholarship:\n1. Go to 'Apply Now' on the homepage\n2. Fill out the application form\n3. Upload required documents:\n   - Class Card/Certificate of Grades\n   - Certificate of Employment/COR\n   - ID Card\n   - Letter of Intent\n   - 2x2 ID Picture\n\nNote: You can only submit ONE application per account.",
                    "You can track your application status in the Progress Tracker. Check if all documents are approved!",
                ]
            },
            'documents': {
                'keywords': ['document', 'upload', 'file', 'picture', 'photo', 'id', 'grades'],
                'responses': [
                    "Required documents:\n✓ Class Card/Certificate of Grades\n✓ Certificate of Employment or Certificate of Registration\n✓ Valid ID Card\n✓ Letter of Intent\n✓ 2x2 ID Picture\n\nSupported formats: JPG, PNG, PDF\nMax file size: 5MB per document"
                ]
            },
            'tracker': {
                'keywords': ['tracker', 'progress', 'status', 'check application', 'pending'],
                'responses': [
                    "To check your application status:\n1. Login to your account\n2. Click 'Progress Tracker' in the menu\n3. View your document approval status\n\nStatus meanings:\n🟢 Approved - Document accepted\n🟡 Pending Review - Waiting for admin review\n🔴 Rejected - Needs resubmission\n⚪ Missing - Not yet uploaded"
                ]
            },
            'payout': {
                'keywords': ['payout', 'allowance', 'money', 'cash', 'qr', 'qr code', 'scan'],
                'responses': [
                    "About payouts:\n• QR codes are sent after grade submission approval\n• Check your email or download from the system\n• Present QR code during payout schedule\n• Each QR code is ONE-TIME USE only\n• Cannot be reused across different announcements"
                ]
            },
            'account': {
                'keywords': ['account', 'login', 'password', 'username', 'forgot password', 'reset', 'email'],
                'responses': [
                    "Account issues:\n\nForgot Password:\n1. Click 'Forgot Password' on login page\n2. Enter your email\n3. Check email for OTP code\n4. Enter OTP and set new password\n\nUsername: Your registered username\nContact admin if you can't access your account."
                ]
            },
            'grades': {
                'keywords': ['grades', 'gpa', 'submit grades', 'academic', 'semester'],
                'responses': [
                    "Grade submission:\n• Grades are submitted by admin after each semester\n• Check announcements for grade submission schedules\n• Your QR code is generated after grade approval\n• Maintain required GPA to continue receiving scholarship"
                ]
            },
            'announcements': {
                'keywords': ['announcement', 'news', 'update', 'schedule', 'event'],
                'responses': [
                    "View announcements:\n1. Go to 'Announcements' page\n2. Check pinned announcements first\n3. Read important dates and schedules\n\nAnnouncement types:\n📢 General Updates\n💰 Payout Schedules\n📝 Grade Submission Deadlines\n📚 Program Information"
                ]
            },
            'messages': {
                'keywords': ['message', 'inbox', 'send message', 'admin contact'],
                'responses': [
                    "Messaging system:\n• Go to 'Messages' to contact admin\n• Compose new message using '+ New Message'\n• Check Inbox for replies\n• Sent messages are in 'Sent' folder\n• Archive old messages to keep inbox clean"
                ]
            },
            'requirements': {
                'keywords': ['requirement', 'need', 'must have', 'qualifications'],
                'responses': [
                    "Scholarship Requirements:\n✓ Resident of General Tinio, Nueva Ecija\n✓ Enrolled in college/university\n✓ Maintain required GPA\n✓ Submit documents on time\n✓ Attend required orientations\n✓ Follow scholarship guidelines\n\nContact admin for specific program requirements."
                ]
            },
            'contact': {
                'keywords': ['contact', 'phone', 'office', 'location', 'address'],
                'responses': [
                    "Contact Information:\n📧 Municipal Government of General Tinio\n📍 General Tinio, Nueva Ecija\n\nFor urgent concerns, use the 'Request Live Assistant' button to chat with admin support."
                ]
            },
            'technical': {
                'keywords': ['error', 'not working', 'bug', 'problem', 'issue', 'cant', 'cannot', 'broken', 'slow', 'crash'],
                'responses': [
                    "Technical issues? Try these:\n\n1. Refresh the page (F5)\n2. Clear browser cache\n3. Try different browser (Chrome recommended)\n4. Check internet connection\n5. Make sure files are under 5MB\n\nStill having problems? Click 'Request Live Assistant' for immediate help!"
                ]
            },
            'greeting': {
                'keywords': ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening', 'help'],
                'responses': [
                    "Hello! 👋 I'm the Scholar ng Bayan Support Bot. I can help you with:\n\n• Application process\n• Document requirements\n• Tracking your application\n• Payout information\n• Account issues\n• Technical problems\n\nWhat would you like to know?"
                ]
            },
            'thanks': {
                'keywords': ['thank', 'thanks', 'salamat', 'appreciate'],
                'responses': [
                    "You're welcome! 😊 Is there anything else I can help you with?\n\nIf you need personalized assistance, click 'Request Live Assistant' to chat with our support team!"
                ]
            }
        }
    
    def get_response(self, user_message):
        """Generate bot response based on user message"""
        if not user_message or len(user_message.strip()) == 0:
            return "I'm sorry, I didn't receive your message. How can I help you today?"
        
        message_lower = user_message.lower().strip()
        
        # Check each category
        for category, data in self.knowledge_base.items():
            for keyword in data['keywords']:
                if keyword in message_lower:
                    # Return first response (can be randomized)
                    return data['responses'][0]
        
        # Default response if no match
        return ("I'm not sure I understand your question. Here are some topics I can help with:\n\n"
                "• 📝 Application Process\n"
                "• 📄 Document Requirements\n"
                "• 📊 Progress Tracking\n"
                "• 💰 Payout Information\n"
                "• 👤 Account Issues\n"
                "• 🔧 Technical Problems\n\n"
                "Try asking about any of these topics, or click 'Request Live Assistant' "
                "to chat with a real person!")
    
    def generate_suggestions(self):
        """Generate quick reply suggestions"""
        return [
            "How do I apply?",
            "What documents do I need?",
            "Check application status",
            "Payout schedule",
            "Forgot password",
            "Technical problem"
        ]

# Create singleton instance
bot = SupportBot()
