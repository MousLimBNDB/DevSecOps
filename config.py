# config.py

DATABASE_NAME = 'university.db'
DATABASE_PATH = 'database/'

# Material UI Dark Mode Color Palette
PRIMARY_COLOR = "#90CAF9"  # Light Blue 200 (for accents)
PRIMARY_DARK_COLOR = "#2196F3" # Blue 500 (for primary elements)
ACCENT_COLOR = "#FFD54F"   # Amber 300
BACKGROUND_COLOR = "#303030" # Grey 900 (Main background)
SURFACE_COLOR = "#424242"   # Grey 800 (Card/surface background)
TEXT_COLOR = "#FFFFFF"     # White (for primary text)
LIGHT_TEXT_COLOR = "#BDBDBD" # Grey 400 (for secondary text)
ERROR_COLOR = "#EF9A9A"    # Red 200
SUCCESS_COLOR = "#A5D6A7"  # Green 200

ID_PREFIXES = {
    "Student": "STU",
    "Faculty": "FAC",
    "Staff": "STF",
    "PhD Student": "PHD",
    "Temporary": "TMP",
    "IT Admin": "ADM",
}

STATUS_TRANSITIONS = {
    "Pending": ["Active"],
    "Active": ["Suspended", "Inactive"],
    "Suspended": ["Active"],
    "Inactive": ["Archived"],
    "Archived": [], # Cannot transition from Archived
}

# --- NEW DEMAND --- Email Configuration for MFA
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
try:
    from creds import SSENDER_EMAIL, SSENDER_PASSWORD, DEMO_RECIPIENT_EMAIL
    SENDER_EMAIL = SSENDER_EMAIL
    SENDER_PASSWORD = SSENDER_PASSWORD
    DEMO_RECIPIENT_EMAIL = DEMO_RECIPIENT_EMAIL
except ImportError:
    SENDER_EMAIL = "-------@gmail.com"  # The email that will send the codes
    SENDER_PASSWORD = "--------"  # Google App Password (NOT your normal password)
    DEMO_RECIPIENT_EMAIL = "------@gmail.com"  # ALL demo emails will go here