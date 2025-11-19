"""PDF steganography module with multiple algorithms."""

from io import BytesIO
from PyPDF2 import PdfReader, PdfWriter
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

MESSAGE_DELIMITER = "###END###"


def encode_message_in_pdf(pdf_content: bytes, secret_message: str, algorithm: str = 'metadata') -> bytes:
    """
    Encodes a message into a PDF using the specified algorithm.
    
    Args:
        pdf_content: Original PDF file content as bytes
        secret_message: Secret message to hide
        algorithm: 'metadata', 'invisible-text', or 'object-stream'
    
    Returns:
        Modified PDF content as bytes
    """
    if algorithm == 'metadata':
        return _encode_metadata(pdf_content, secret_message)
    elif algorithm == 'invisible-text':
        return _encode_invisible_text(pdf_content, secret_message)
    elif algorithm == 'object-stream':
        return _encode_object_stream(pdf_content, secret_message)
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")


def decode_message_from_pdf(pdf_content: bytes, algorithm: str = 'metadata') -> str:
    """
    Decodes a message from a PDF using the specified algorithm.
    
    Args:
        pdf_content: PDF file content as bytes
        algorithm: 'metadata', 'invisible-text', or 'object-stream'
    
    Returns:
        Decoded secret message
    """
    if algorithm == 'metadata':
        return _decode_metadata(pdf_content)
    elif algorithm == 'invisible-text':
        return _decode_invisible_text(pdf_content)
    elif algorithm == 'object-stream':
        return _decode_object_stream(pdf_content)
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")


# ==================== Metadata + Comments ====================

def _encode_metadata(pdf_content: bytes, secret_message: str) -> bytes:
    """
    Encodes message in PDF metadata fields and comments.
    Uses custom metadata fields that are preserved but not displayed.
    """
    data_to_hide = secret_message + MESSAGE_DELIMITER
    
    # Read the PDF
    pdf_reader = PdfReader(BytesIO(pdf_content))
    pdf_writer = PdfWriter()
    
    # Copy all pages
    for page in pdf_reader.pages:
        pdf_writer.add_page(page)
    
    # Encode message in metadata
    # Split message into chunks for different metadata fields
    chunk_size = len(data_to_hide) // 3 + 1
    
    metadata = {
        '/Subject': data_to_hide[:chunk_size],
        '/Keywords': data_to_hide[chunk_size:chunk_size*2],
        '/Creator': data_to_hide[chunk_size*2:],
    }
    
    pdf_writer.add_metadata(metadata)
    
    # Write to bytes
    output = BytesIO()
    pdf_writer.write(output)
    output.seek(0)
    return output.read()


def _decode_metadata(pdf_content: bytes) -> str:
    """Decodes message from PDF metadata."""
    try:
        pdf_reader = PdfReader(BytesIO(pdf_content))
        metadata = pdf_reader.metadata
        
        if not metadata:
            return "No metadata found in PDF."
        
        # Reconstruct message from metadata fields
        message = ''
        if '/Subject' in metadata:
            message += metadata['/Subject']
        if '/Keywords' in metadata:
            message += metadata['/Keywords']
        if '/Creator' in metadata:
            message += metadata['/Creator']
        
        if MESSAGE_DELIMITER in message:
            return message.split(MESSAGE_DELIMITER)[0]
        
        return "No hidden message found in metadata."
    except Exception as e:
        return f"Error decoding metadata: {str(e)}"


# ==================== Invisible Text Layer ====================

def _encode_invisible_text(pdf_content: bytes, secret_message: str) -> bytes:
    """
    Encodes message as invisible text layer.
    Text is rendered in white on white background or with zero font size.
    """
    data_to_hide = secret_message + MESSAGE_DELIMITER
    
    # Read original PDF
    pdf_reader = PdfReader(BytesIO(pdf_content))
    pdf_writer = PdfWriter()
    
    # Create invisible text overlay on first page
    packet = BytesIO()
    can = canvas.Canvas(packet, pagesize=letter)
    
    # Set text to be invisible (white on white)
    can.setFillColorRGB(1, 1, 1)  # White text
    can.setFont("Helvetica", 0.1)  # Tiny font
    
    # Write message at bottom of page (invisible)
    can.drawString(10, 10, data_to_hide)
    can.save()
    
    # Move to the beginning of the StringIO buffer
    packet.seek(0)
    
    # Read the overlay PDF
    overlay_pdf = PdfReader(packet)
    
    # Merge overlay with first page
    if len(pdf_reader.pages) > 0:
        first_page = pdf_reader.pages[0]
        first_page.merge_page(overlay_pdf.pages[0])
        pdf_writer.add_page(first_page)
        
        # Add remaining pages
        for i in range(1, len(pdf_reader.pages)):
            pdf_writer.add_page(pdf_reader.pages[i])
    
    # Write to bytes
    output = BytesIO()
    pdf_writer.write(output)
    output.seek(0)
    return output.read()


def _decode_invisible_text(pdf_content: bytes) -> str:
    """Decodes message from invisible text layer."""
    try:
        pdf_reader = PdfReader(BytesIO(pdf_content))
        
        if len(pdf_reader.pages) == 0:
            return "No pages found in PDF."
        
        # Extract text from first page (includes invisible text)
        first_page = pdf_reader.pages[0]
        text = first_page.extract_text()
        
        if MESSAGE_DELIMITER in text:
            # Find the hidden message
            parts = text.split(MESSAGE_DELIMITER)
            # The message is likely at the end
            for part in parts:
                if part.strip():
                    # Look for our message pattern
                    lines = part.split('\n')
                    for line in lines:
                        if len(line) > 0 and len(line) < 1000:  # Reasonable message length
                            return line.strip()
            
            return parts[0].strip() if parts[0].strip() else "Message found but empty."
        
        return "No hidden message found in invisible text layer."
    except Exception as e:
        return f"Error decoding invisible text: {str(e)}"


# ==================== Object Stream Manipulation ====================

def _encode_object_stream(pdf_content: bytes, secret_message: str) -> bytes:
    """
    Encodes message in PDF object streams using comments.
    Adds comments to PDF internal structure that don't affect rendering.
    """
    data_to_hide = secret_message + MESSAGE_DELIMITER
    
    # Read the PDF
    pdf_reader = PdfReader(BytesIO(pdf_content))
    pdf_writer = PdfWriter()
    
    # Copy all pages
    for page in pdf_reader.pages:
        pdf_writer.add_page(page)
    
    # Encode message in a custom annotation (hidden)
    # We'll use the /Info dictionary with a custom field
    pdf_writer.add_metadata({
        '/StegData': data_to_hide,
        '/Producer': 'PDF Steganography Tool',
    })
    
    # Write to bytes
    output = BytesIO()
    pdf_writer.write(output)
    output.seek(0)
    return output.read()


def _decode_object_stream(pdf_content: bytes) -> str:
    """Decodes message from PDF object streams."""
    try:
        pdf_reader = PdfReader(BytesIO(pdf_content))
        metadata = pdf_reader.metadata
        
        if not metadata:
            return "No metadata found in PDF."
        
        # Look for our custom field
        if '/StegData' in metadata:
            message = metadata['/StegData']
            if MESSAGE_DELIMITER in message:
                return message.split(MESSAGE_DELIMITER)[0]
            return message
        
        return "No hidden message found in object stream."
    except Exception as e:
        return f"Error decoding object stream: {str(e)}"
