"""Text file steganography module."""


def encode_message_in_text(content: str, secret_message: str) -> str:
    """Encodes a secret message into a text file using markers."""
    new_content = f"---BEGIN SECRET---\n{secret_message}\n---END SECRET---\n\n{content}"
    return new_content


def decode_message_from_text(content: str) -> str:
    """Decodes a secret message from a text file."""
    start_marker = "---BEGIN SECRET---\n"
    end_marker = "\n---END SECRET---"
    
    start_index = content.find(start_marker)
    end_index = content.find(end_marker)

    if start_index != -1 and end_index != -1:
        decoded_message = content[start_index + len(start_marker):end_index]
        return decoded_message
    else:
        return "No hidden message markers found in text file."
