"""Text file steganography module with multiple algorithms."""

import re

MESSAGE_DELIMITER = "###END###"


def encode_message_in_text(content: str, secret_message: str, algorithm: str = 'whitespace') -> str:
    """
    Encodes a message into text using the specified algorithm.
    
    Args:
        content: Original text content
        secret_message: Secret message to hide
        algorithm: 'whitespace', 'zero-width', or 'synonym'
    
    Returns:
        Modified text with hidden message
    """
    if algorithm == 'whitespace':
        return _encode_whitespace(content, secret_message)
    elif algorithm == 'zero-width':
        return _encode_zero_width(content, secret_message)
    elif algorithm == 'synonym':
        return _encode_synonym(content, secret_message)
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")


def decode_message_from_text(content: str, algorithm: str = 'whitespace') -> str:
    """
    Decodes a message from text using the specified algorithm.
    
    Args:
        content: Text content with hidden message
        algorithm: 'whitespace', 'zero-width', or 'synonym'
    
    Returns:
        Decoded secret message
    """
    if algorithm == 'whitespace':
        return _decode_whitespace(content)
    elif algorithm == 'zero-width':
        return _decode_zero_width(content)
    elif algorithm == 'synonym':
        return _decode_synonym(content)
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")


# ==================== Whitespace Steganography ====================

def _encode_whitespace(content: str, secret_message: str) -> str:
    """
    Encodes message using spaces and tabs at line ends.
    Space = 0, Tab = 1
    """
    data_to_hide = secret_message + MESSAGE_DELIMITER
    binary_data = ''.join(format(ord(char), '08b') for char in data_to_hide)
    
    lines = content.split('\n')
    bit_index = 0
    
    for i in range(len(lines)):
        if bit_index >= len(binary_data):
            break
        
        # Remove existing trailing whitespace
        lines[i] = lines[i].rstrip()
        
        # Add 8 bits per line using space/tab encoding
        bits_to_encode = min(8, len(binary_data) - bit_index)
        whitespace = ''
        
        for j in range(bits_to_encode):
            if binary_data[bit_index] == '0':
                whitespace += ' '  # Space = 0
            else:
                whitespace += '\t'  # Tab = 1
            bit_index += 1
        
        lines[i] += whitespace
    
    if bit_index < len(binary_data):
        # Need more lines, add empty ones
        while bit_index < len(binary_data):
            bits_to_encode = min(8, len(binary_data) - bit_index)
            whitespace = ''
            for j in range(bits_to_encode):
                if binary_data[bit_index] == '0':
                    whitespace += ' '
                else:
                    whitespace += '\t'
                bit_index += 1
            lines.append(whitespace)
    
    return '\n'.join(lines)


def _decode_whitespace(content: str) -> str:
    """Decodes message from trailing whitespace."""
    lines = content.split('\n')
    binary_message = ''
    
    for line in lines:
        # Extract trailing whitespace
        trailing = len(line) - len(line.rstrip())
        if trailing > 0:
            whitespace = line[-trailing:]
            for char in whitespace:
                if char == ' ':
                    binary_message += '0'
                elif char == '\t':
                    binary_message += '1'
    
    # Convert binary to text
    message = ''
    for i in range(0, len(binary_message), 8):
        if i + 8 <= len(binary_message):
            byte = binary_message[i:i+8]
            char = chr(int(byte, 2))
            message += char
            
            if message.endswith(MESSAGE_DELIMITER):
                return message[:-len(MESSAGE_DELIMITER)]
    
    return "No hidden message found in whitespace."


# ==================== Zero-Width Unicode Steganography ====================

# Zero-width characters
ZERO_WIDTH_SPACE = '\u200B'      # 0
ZERO_WIDTH_NON_JOINER = '\u200C'  # 1
ZERO_WIDTH_JOINER = '\u200D'      # Separator between characters

def _encode_zero_width(content: str, secret_message: str) -> str:
    """
    Encodes message using zero-width Unicode characters.
    Inserts invisible characters between words.
    """
    data_to_hide = secret_message + MESSAGE_DELIMITER
    binary_data = ''.join(format(ord(char), '08b') for char in data_to_hide)
    
    # Convert binary to zero-width characters
    zero_width_message = ''
    for bit in binary_data:
        if bit == '0':
            zero_width_message += ZERO_WIDTH_SPACE
        else:
            zero_width_message += ZERO_WIDTH_NON_JOINER
    
    # Insert after first word or at the beginning
    words = content.split(' ', 1)
    if len(words) > 1:
        return words[0] + ZERO_WIDTH_JOINER + zero_width_message + ZERO_WIDTH_JOINER + ' ' + words[1]
    else:
        return ZERO_WIDTH_JOINER + zero_width_message + ZERO_WIDTH_JOINER + content


def _decode_zero_width(content: str) -> str:
    """Decodes message from zero-width Unicode characters."""
    # Extract zero-width characters
    binary_message = ''
    
    for char in content:
        if char == ZERO_WIDTH_SPACE:
            binary_message += '0'
        elif char == ZERO_WIDTH_NON_JOINER:
            binary_message += '1'
    
    if not binary_message:
        return "No zero-width characters found."
    
    # Convert binary to text
    message = ''
    for i in range(0, len(binary_message), 8):
        if i + 8 <= len(binary_message):
            byte = binary_message[i:i+8]
            try:
                char = chr(int(byte, 2))
                message += char
                
                if message.endswith(MESSAGE_DELIMITER):
                    return message[:-len(MESSAGE_DELIMITER)]
            except:
                continue
    
    return "No valid hidden message found in zero-width characters."


# ==================== Synonym-Based Steganography ====================

# Simple synonym dictionary for demonstration
SYNONYM_PAIRS = {
    'good': ['great', 'excellent', 'fine', 'nice'],
    'bad': ['poor', 'terrible', 'awful', 'horrible'],
    'big': ['large', 'huge', 'enormous', 'massive'],
    'small': ['tiny', 'little', 'mini', 'petite'],
    'fast': ['quick', 'rapid', 'swift', 'speedy'],
    'slow': ['sluggish', 'gradual', 'leisurely', 'unhurried'],
    'happy': ['joyful', 'cheerful', 'delighted', 'pleased'],
    'sad': ['unhappy', 'sorrowful', 'gloomy', 'melancholy'],
    'smart': ['intelligent', 'clever', 'bright', 'brilliant'],
    'easy': ['simple', 'effortless', 'straightforward', 'uncomplicated'],
}

# Reverse mapping
REVERSE_SYNONYMS = {}
for original, synonyms in SYNONYM_PAIRS.items():
    for idx, syn in enumerate(synonyms):
        REVERSE_SYNONYMS[syn] = (original, idx)


def _encode_synonym(content: str, secret_message: str) -> str:
    """
    Encodes message by substituting words with synonyms.
    Each synonym index represents 2 bits.
    """
    data_to_hide = secret_message + MESSAGE_DELIMITER
    binary_data = ''.join(format(ord(char), '08b') for char in data_to_hide)
    
    words = content.split()
    bit_index = 0
    modified_words = []
    
    # First pass: try to encode using existing words
    for word in words:
        word_lower = word.lower().strip('.,!?;:')
        
        if word_lower in SYNONYM_PAIRS and bit_index < len(binary_data):
            # Get 2 bits to determine which synonym to use
            if bit_index + 1 < len(binary_data):
                two_bits = binary_data[bit_index:bit_index+2]
                synonym_index = int(two_bits, 2)
                bit_index += 2
                
                # Replace with synonym
                synonym = SYNONYM_PAIRS[word_lower][synonym_index]
                
                # Preserve capitalization
                if word[0].isupper():
                    synonym = synonym.capitalize()
                
                # Preserve punctuation
                punctuation = ''
                for char in word[::-1]:
                    if char in '.,!?;:':
                        punctuation = char + punctuation
                    else:
                        break
                
                modified_words.append(synonym + punctuation)
            else:
                modified_words.append(word)
        else:
            modified_words.append(word)
    
    # If we haven't encoded all bits, append carrier words
    if bit_index < len(binary_data):
        # Add words from dictionary to carry remaining bits
        available_words = list(SYNONYM_PAIRS.keys())
        word_idx = 0
        
        while bit_index < len(binary_data):
            if bit_index + 1 < len(binary_data):
                two_bits = binary_data[bit_index:bit_index+2]
                synonym_index = int(two_bits, 2)
                bit_index += 2
                
                # Use a carrier word and replace with synonym
                carrier_word = available_words[word_idx % len(available_words)]
                synonym = SYNONYM_PAIRS[carrier_word][synonym_index]
                modified_words.append(synonym)
                word_idx += 1
            else:
                break
    
    return ' '.join(modified_words)


def _decode_synonym(content: str) -> str:
    """Decodes message from synonym substitutions."""
    words = content.split()
    binary_message = ''
    
    for word in words:
        word_lower = word.lower().strip('.,!?;:')
        
        if word_lower in REVERSE_SYNONYMS:
            original, index = REVERSE_SYNONYMS[word_lower]
            # Convert index to 2 bits
            two_bits = format(index, '02b')
            binary_message += two_bits
    
    if not binary_message:
        return "No synonym substitutions found."
    
    # Convert binary to text
    message = ''
    for i in range(0, len(binary_message), 8):
        if i + 8 <= len(binary_message):
            byte = binary_message[i:i+8]
            try:
                char = chr(int(byte, 2))
                message += char
                
                if message.endswith(MESSAGE_DELIMITER):
                    return message[:-len(MESSAGE_DELIMITER)]
            except:
                continue
    
    return "No valid hidden message found in synonyms."
