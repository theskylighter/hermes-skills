"""
PDF Password Unlock Module

Handles password-protected credit card statement PDFs from Indian banks.
Supports common password patterns: DOB (DDMMYYYY), PAN, last 4 digits, etc.
"""

try:
    import pikepdf
    PIKEPDF_AVAILABLE = True
except ImportError:
    pikepdf = None
    PIKEPDF_AVAILABLE = False

from pathlib import Path
from typing import List, Optional, Tuple
import re
from datetime import datetime


# Common password patterns for Indian bank statements
PASSWORD_PATTERNS = [
    # DOB patterns
    lambda dob: dob.strftime("%d%m%Y") if dob else None,      # DDMMYYYY
    lambda dob: dob.strftime("%d%m%y") if dob else None,       # DDMMYY
    lambda dob: dob.strftime("%m%Y") if dob else None,         # MMYYYY
    lambda dob: dob.strftime("%Y") if dob else None,           # YYYY
    
    # PAN-based (first 4 + last 4, etc.)
    lambda pan: pan[:4].lower() if pan else None,
    lambda pan: pan[-4:].upper() if pan else None,
    lambda pan: pan.lower() if pan else None,
    lambda pan: pan.upper() if pan else None,
    
    # Card last 4 digits
    lambda card_last4: card_last4 if card_last4 else None,
    
    # Common static passwords
    "1234",
    "123456",
    "0000",
    "password",
    "statement",
]


def generate_password_candidates(
    dob: Optional[str] = None,
    pan: Optional[str] = None,
    card_last4: Optional[str] = None,
    custom_patterns: Optional[List[str]] = None
) -> List[str]:
    """
    Generate list of password candidates to try.
    
    Args:
        dob: Date of birth in YYYY-MM-DD format
        pan: PAN card number
        card_last4: Last 4 digits of card
        custom_patterns: Additional patterns to try
    
    Returns:
        List of password strings to attempt
    """
    candidates = []
    
    # Parse DOB if provided
    dob_obj = None
    if dob:
        try:
            dob_obj = datetime.strptime(dob, "%Y-%m-%d")
        except ValueError:
            pass
    
    # Apply pattern functions
    for pattern_fn in PASSWORD_PATTERNS:
        try:
            if callable(pattern_fn):
                result = None
                if dob_obj and 'dob' in pattern_fn.__code__.co_varnames:
                    result = pattern_fn(dob_obj)
                elif pan and 'pan' in pattern_fn.__code__.co_varnames:
                    result = pattern_fn(pan)
                elif card_last4 and 'card_last4' in pattern_fn.__code__.co_varnames:
                    result = pattern_fn(card_last4)
                else:
                    result = pattern_fn()
                
                if result:
                    candidates.append(str(result))
            else:
                # Static password
                candidates.append(str(pattern_fn))
        except Exception:
            continue
    
    # Add custom patterns
    if custom_patterns:
        candidates.extend(custom_patterns)
    
    # Deduplicate while preserving order
    seen = set()
    unique_candidates = []
    for c in candidates:
        if c not in seen:
            seen.add(c)
            unique_candidates.append(c)
    
    return unique_candidates


def unlock_pdf(
    pdf_path: Path,
    passwords: List[str],
    output_path: Optional[Path] = None
) -> Tuple[bool, Optional[bytes], Optional[str]]:
    """
    Attempt to unlock a password-protected PDF.
    
    Args:
        pdf_path: Path to the encrypted PDF
        passwords: List of passwords to try
        output_path: Optional path to save unlocked PDF
    
    Returns:
        Tuple of (success, unlocked_bytes, password_used)
    """
    if not PIKEPDF_AVAILABLE:
        raise RuntimeError("pikepdf not installed. Install with: pip install pikepdf")
    
    for pwd in passwords:
        try:
            pdf = pikepdf.open(pdf_path, password=pwd)
            # Remove encryption by saving without password
            unlocked_bytes = pdf.save_to_bytes()
            
            if output_path:
                with open(output_path, 'wb') as f:
                    f.write(unlocked_bytes)
            
            pdf.close()
            return True, unlocked_bytes, pwd
            
        except pikepdf.PasswordError:
            continue
        except Exception as e:
            # Other errors (corrupt file, etc.)
            continue
    
    return False, None, None


def unlock_pdf_with_fallback(
    pdf_path: Path,
    dob: Optional[str] = None,
    pan: Optional[str] = None,
    card_last4: Optional[str] = None,
    custom_patterns: Optional[List[str]] = None,
    output_path: Optional[Path] = None
) -> Tuple[bool, Optional[bytes], Optional[str]]:
    """
    High-level unlock with automatic password candidate generation.
    """
    candidates = generate_password_candidates(
        dob=dob,
        pan=pan,
        card_last4=card_last4,
        custom_patterns=custom_patterns
    )
    
    return unlock_pdf(pdf_path, candidates, output_path)


def extract_text_from_pdf(pdf_path: Path, password: Optional[str] = None) -> str:
    """
    Extract text from PDF using pdftotext (poppler-utils).
    Falls back to pikepdf if pdftotext fails.
    """
    import subprocess
    
    # Try pdftotext first (best for complex layouts)
    try:
        cmd = ["pdftotext", "-layout", str(pdf_path), "-"]
        if password:
            cmd = ["pdftotext", "-layout", "-upw", password, str(pdf_path), "-"]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    
    # Fallback: try without -layout
    try:
        cmd = ["pdftotext", str(pdf_path), "-"]
        if password:
            cmd = ["pdftotext", "-upw", password, str(pdf_path), "-"]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    
    # Last resort: pikepdf text extraction
    try:
        pdf = pikepdf.open(pdf_path, password=password) if password else pikepdf.open(pdf_path)
        text_parts = []
        for page in pdf.pages:
            text_parts.append(page.get("/Contents", b"").decode('utf-8', errors='ignore'))
        pdf.close()
        return "\n".join(text_parts)
    except Exception:
        pass
    
    return ""


if __name__ == "__main__":
    # Test password generation
    candidates = generate_password_candidates(
        dob="1995-03-15",
        pan="ABCDE1234F",
        card_last4="1234"
    )
    print(f"Generated {len(candidates)} candidates:")
    for c in candidates[:20]:
        print(f"  {c}")
    if len(candidates) > 20:
        print(f"  ... and {len(candidates) - 20} more")