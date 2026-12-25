# Add only notes a pharmacist has checked. Keys are lowercase medicine names.
WARNINGS = {
    "augmentin": "Example note: confirm food instructions with your pharmacist.",
}

def warnings_for(name):
    n = str(name).lower()
    return [msg for key, msg in WARNINGS.items() if key in n]