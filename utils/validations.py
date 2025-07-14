from email_validator import validate_email, EmailNotValidError
from disposable_email_domains import blocklist

BANNED_DOMAINS = {"test.com", "spam.com", "example.com", "fakeemail.com"}

def validate_user_email(email, existing_emails=set()):
    if not email:
        return False, "Please enter an email address."
    
    try: 
        valid = validate_email(email)
        email = valid.email
        domain = email.split('@')[1].lower()
    except EmailNotValidError as e:
        return False, str(e)
    
    if domain in blocklist or domain in BANNED_DOMAINS:
        return False, "Dispoable or temporary email addresses are not allowed."
    
    if email in existing_emails:
        return False, "You are already subscribed."
    
    return True, email