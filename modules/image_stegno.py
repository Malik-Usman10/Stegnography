"""Image steganography module with multiple algorithms: LSB, F5, and DCT."""

import numpy as np
from PIL import Image
from scipy.fftpack import dct, idct
import io

MESSAGE_STOP_MARKER = b'###END###'
BITS_PER_CHANNEL = 1  # Using 1 bit (LSB) per color channel


def encode_message_in_image(img: Image, message: str, algorithm: str = 'lsb') -> Image:
    """
    Encodes a message into an image using the specified algorithm.
    
    Args:
        img: PIL Image object
        message: Secret message to hide
        algorithm: 'lsb', 'f5', or 'dct'
    
    Returns:
        Encoded PIL Image object
    """
    if algorithm == 'lsb':
        return _encode_lsb(img, message)
    elif algorithm == 'f5':
        return _encode_f5(img, message)
    elif algorithm == 'dct':
        return _encode_dct(img, message)
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")


def _encode_lsb(img: Image, message: str) -> Image:
    """Encodes a message into an image using LSB steganography."""
    # Convert message to bytes and append stop marker
    data_to_hide = message.encode('utf-8') + MESSAGE_STOP_MARKER
    
    # Check capacity: 3 channels (RGB) * BITS_PER_CHANNEL bits per pixel
    max_bytes = (img.width * img.height * 3 * BITS_PER_CHANNEL) / 8
    if len(data_to_hide) > max_bytes:
        raise ValueError(f"Message too long! Max capacity is approx. {int(max_bytes)} bytes.")
    
    # Convert data to a list of bits
    binary_data = [int(bit) for byte in data_to_hide for bit in f'{byte:08b}']
    
    pixels = list(img.getdata())
    encoded_pixels = []
    bit_index = 0
    
    for pixel in pixels:
        r, g, b = pixel[:3]  # Ignore alpha channel if present
        new_pixel = list(pixel)
        
        # Modify LSB of R, G, B channels
        for i, channel in enumerate([r, g, b]):
            if bit_index < len(binary_data):
                # Clear the LSB (AND with 254) and set the message bit (OR with bit)
                new_pixel[i] = (channel & 254) | binary_data[bit_index]
                bit_index += 1
            else:
                break
        
        encoded_pixels.append(tuple(new_pixel))
        if bit_index >= len(binary_data):
            break

    # Fill the rest of the image with original pixels
    encoded_pixels.extend(pixels[len(encoded_pixels):])
    
    img.putdata(encoded_pixels)
    return img


def decode_message_from_image(img: Image, algorithm: str = 'lsb') -> str:
    """
    Decodes a message from an image using the specified algorithm.
    
    Args:
        img: PIL Image object
        algorithm: 'lsb', 'f5', or 'dct'
    
    Returns:
        Decoded message string
    """
    if algorithm == 'lsb':
        return _decode_lsb(img)
    elif algorithm == 'f5':
        return _decode_f5(img)
    elif algorithm == 'dct':
        return _decode_dct(img)
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")


def _decode_lsb(img: Image) -> str:
    """Decodes a message from an image using LSB steganography."""
    pixels = img.getdata()
    binary_message = ""
    byte_sequence = bytearray()
    
    for pixel in pixels:
        r, g, b = pixel[:3]
        
        # Extract LSB from R, G, B channels
        for channel in [r, g, b]:
            binary_message += str(channel & 1)
            
            # When we have a full byte (8 bits)
            if len(binary_message) % 8 == 0:
                byte_str = binary_message[-8:]
                byte_val = int(byte_str, 2)
                byte_sequence.append(byte_val)
                
                # Check for the stop marker
                if byte_sequence.endswith(MESSAGE_STOP_MARKER):
                    decoded_bytes = byte_sequence[:-len(MESSAGE_STOP_MARKER)]
                    return decoded_bytes.decode('utf-8')
    
    return "Could not find a valid secret message marker."


# ==================== F5 Algorithm (JPEG Steganography) ====================

def _encode_f5(img: Image, message: str) -> Image:
    """
    F5 Algorithm - Embeds data in DCT coefficients using permutation and modulation.
    Works in frequency domain to survive JPEG compression.
    """
    data_to_hide = message.encode('utf-8') + MESSAGE_STOP_MARKER
    
    # Convert to YCbCr (better for JPEG)
    img_ycbcr = img.convert('YCbCr')
    img_array = np.array(img_ycbcr)
    
    height, width = img_array.shape[:2]
    new_height = (height // 8) * 8
    new_width = (width // 8) * 8
    img_array = img_array[:new_height, :new_width]
    
    # Convert data to bits
    binary_data = [int(bit) for byte in data_to_hide for bit in f'{byte:08b}']
    
    # Check capacity - use Y channel only, 10 coefficients per block
    num_blocks = (new_height // 8) * (new_width // 8)
    max_bits = num_blocks * 10
    if len(binary_data) > max_bits:
        raise ValueError(f"Message too long for F5! Max capacity is approx. {max_bits // 8} bytes.")
    
    bit_index = 0
    
    # Work on Y channel (luminance)
    y_channel = img_array[:, :, 0].astype(float)
    
    # Use fewer, more robust positions (F5 style - avoiding DC and high freq)
    coeff_positions = [
        (1, 2), (2, 1), (2, 2), (3, 1), (1, 3),
        (2, 3), (3, 2), (3, 3), (4, 2), (2, 4)
    ]
    
    # Process 8x8 blocks
    for i in range(0, new_height, 8):
        for j in range(0, new_width, 8):
            if bit_index >= len(binary_data):
                break
                
            block = y_channel[i:i+8, j:j+8]
            dct_block = dct(dct(block.T, norm='ortho').T, norm='ortho')
            
            # Embed in ALL positions consistently (no skipping)
            for pos in coeff_positions:
                if bit_index >= len(binary_data):
                    break
                    
                x, y = pos
                coeff = dct_block[x, y]
                
                # Quantization-based embedding (similar to JPEG quantization)
                quant = 10  # Quantization step
                quantized = round(coeff / quant)
                
                # Ensure non-zero for robustness
                if quantized == 0:
                    quantized = 1 if coeff >= 0 else -1
                
                # Embed bit using parity of quantized value
                if binary_data[bit_index] == 0:
                    # Make even
                    if abs(quantized) % 2 != 0:
                        if quantized > 0:
                            quantized += 1
                        else:
                            quantized -= 1
                else:
                    # Make odd
                    if abs(quantized) % 2 == 0:
                        if quantized > 0:
                            quantized += 1
                        else:
                            quantized -= 1
                
                # Reconstruct coefficient
                dct_block[x, y] = quantized * quant
                bit_index += 1
            
            # Inverse DCT
            idct_block = idct(idct(dct_block.T, norm='ortho').T, norm='ortho')
            y_channel[i:i+8, j:j+8] = idct_block
        
        if bit_index >= len(binary_data):
            break
    
    img_array[:, :, 0] = np.clip(y_channel, 0, 255).astype(np.uint8)
    
    result_img = Image.fromarray(img_array, 'YCbCr')
    return result_img.convert('RGB')


def _decode_f5(img: Image) -> str:
    """Decodes a message hidden using F5 algorithm."""
    img_ycbcr = img.convert('YCbCr')
    img_array = np.array(img_ycbcr)
    
    height, width = img_array.shape[:2]
    new_height = (height // 8) * 8
    new_width = (width // 8) * 8
    img_array = img_array[:new_height, :new_width]
    
    y_channel = img_array[:, :, 0].astype(float)
    
    binary_message = ""
    byte_sequence = bytearray()
    
    coeff_positions = [
        (1, 2), (2, 1), (2, 2), (3, 1), (1, 3),
        (2, 3), (3, 2), (3, 3), (4, 2), (2, 4)
    ]
    
    quant = 10
    
    # Process 8x8 blocks
    for i in range(0, new_height, 8):
        for j in range(0, new_width, 8):
            block = y_channel[i:i+8, j:j+8]
            dct_block = dct(dct(block.T, norm='ortho').T, norm='ortho')
            
            # Extract from ALL positions (no skipping)
            for pos in coeff_positions:
                x, y = pos
                coeff = dct_block[x, y]
                
                quantized = round(coeff / quant)
                
                # Extract bit from parity of absolute value
                bit = '1' if abs(quantized) % 2 != 0 else '0'
                binary_message += bit
                
                if len(binary_message) % 8 == 0:
                    byte_val = int(binary_message[-8:], 2)
                    byte_sequence.append(byte_val)
                    
                    if byte_sequence.endswith(MESSAGE_STOP_MARKER):
                        decoded_bytes = byte_sequence[:-len(MESSAGE_STOP_MARKER)]
                        return decoded_bytes.decode('utf-8', errors='ignore')
    
    return "Could not find a valid secret message marker."


# ==================== DCT Algorithm (Robust Steganography) ====================

def _encode_dct(img: Image, message: str) -> Image:
    """
    DCT-based steganography - Embeds data in DCT coefficients.
    More robust to compression and image processing than LSB.
    """
    data_to_hide = message.encode('utf-8') + MESSAGE_STOP_MARKER
    
    # Convert to YCbCr color space (better for DCT)
    img_ycbcr = img.convert('YCbCr')
    img_array = np.array(img_ycbcr)
    
    height, width = img_array.shape[:2]
    new_height = (height // 8) * 8
    new_width = (width // 8) * 8
    img_array = img_array[:new_height, :new_width]
    
    binary_data = [int(bit) for byte in data_to_hide for bit in f'{byte:08b}']
    
    # Check capacity
    max_bits = (new_height // 8) * (new_width // 8) * 15  # ~15 bits per block in Y channel
    if len(binary_data) > max_bits:
        raise ValueError(f"Message too long for DCT! Max capacity is approx. {max_bits // 8} bytes.")
    
    bit_index = 0
    
    # Work only on Y (luminance) channel for better quality
    y_channel = img_array[:, :, 0].astype(float)
    
    # Process 8x8 blocks
    for i in range(0, new_height, 8):
        for j in range(0, new_width, 8):
            if bit_index >= len(binary_data):
                break
                
            block = y_channel[i:i+8, j:j+8]
            dct_block = dct(dct(block.T, norm='ortho').T, norm='ortho')
            
            # Embed in mid-frequency coefficients (zigzag pattern)
            embed_positions = [
                (1, 2), (2, 1), (2, 2), (3, 1), (1, 3),
                (1, 4), (2, 3), (3, 2), (4, 1), (3, 3),
                (2, 4), (3, 4), (4, 2), (4, 3), (4, 4)
            ]
            
            for pos in embed_positions:
                if bit_index >= len(binary_data):
                    break
                x, y = pos
                
                # Quantization-based embedding
                coeff = dct_block[x, y]
                quantization_step = 15  # Adjust for robustness vs quality
                
                quantized = round(coeff / quantization_step)
                
                # Embed bit by making quantized value even/odd
                if binary_data[bit_index] == 0:
                    if quantized % 2 != 0:
                        quantized += 1
                else:
                    if quantized % 2 == 0:
                        quantized += 1
                
                dct_block[x, y] = quantized * quantization_step
                bit_index += 1
            
            # Inverse DCT
            idct_block = idct(idct(dct_block.T, norm='ortho').T, norm='ortho')
            y_channel[i:i+8, j:j+8] = idct_block
        
        if bit_index >= len(binary_data):
            break
    
    img_array[:, :, 0] = np.clip(y_channel, 0, 255).astype(np.uint8)
    
    # Convert back to RGB
    result_img = Image.fromarray(img_array, 'YCbCr')
    return result_img.convert('RGB')


def _decode_dct(img: Image) -> str:
    """Decodes a message hidden using DCT algorithm."""
    img_ycbcr = img.convert('YCbCr')
    img_array = np.array(img_ycbcr)
    
    height, width = img_array.shape[:2]
    new_height = (height // 8) * 8
    new_width = (width // 8) * 8
    img_array = img_array[:new_height, :new_width]
    
    y_channel = img_array[:, :, 0].astype(float)
    
    binary_message = ""
    byte_sequence = bytearray()
    quantization_step = 15
    
    # Process 8x8 blocks
    for i in range(0, new_height, 8):
        for j in range(0, new_width, 8):
            block = y_channel[i:i+8, j:j+8]
            dct_block = dct(dct(block.T, norm='ortho').T, norm='ortho')
            
            embed_positions = [
                (1, 2), (2, 1), (2, 2), (3, 1), (1, 3),
                (1, 4), (2, 3), (3, 2), (4, 1), (3, 3),
                (2, 4), (3, 4), (4, 2), (4, 3), (4, 4)
            ]
            
            for pos in embed_positions:
                x, y = pos
                coeff = dct_block[x, y]
                quantized = round(coeff / quantization_step)
                
                # Extract bit from even/odd
                bit = '1' if quantized % 2 != 0 else '0'
                binary_message += bit
                
                if len(binary_message) % 8 == 0:
                    byte_val = int(binary_message[-8:], 2)
                    byte_sequence.append(byte_val)
                    
                    if byte_sequence.endswith(MESSAGE_STOP_MARKER):
                        decoded_bytes = byte_sequence[:-len(MESSAGE_STOP_MARKER)]
                        return decoded_bytes.decode('utf-8', errors='ignore')
    
    return "Could not find a valid secret message marker."
