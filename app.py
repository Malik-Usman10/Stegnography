import os
from io import BytesIO
from flask import Flask, render_template, request, send_file
from PIL import Image

from modules.image_stegno import encode_message_in_image, decode_message_from_image
from modules.text_stegno import encode_message_in_text, decode_message_from_text
from modules.pdf_stegno import encode_message_in_pdf, decode_message_from_pdf

app = Flask(__name__)
# Set a secret key for session management and flashes
app.config['SECRET_KEY'] = 'a_super_secret_key_for_stego_app'
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


# --- Flask Routes ---

@app.route('/', methods=['GET'])
def index():
    """Renders the main encoding/decoding page."""
    return render_template('index.html')

@app.route('/encode', methods=['POST'])
def encode():
    """Handles the encoding request from the form."""
    try:
        file_type = request.form['file-type-encode']
        secret_message = request.form['secret-message']
        carrier_file = request.files['carrier-file-encode']
        
        if not carrier_file or carrier_file.filename == '':
            return "Error: No file selected.", 400

        # --- Image Encoding ---
        if file_type == 'image':
            algorithm = request.form.get('algorithm-encode', 'lsb')
            img = Image.open(carrier_file.stream)
            img = img.convert("RGB")  # Ensure it's a standard format

            encoded_img = encode_message_in_image(img, secret_message, algorithm)
            
            # Save the encoded image to a buffer
            img_io = BytesIO()
            # Use PNG for LSB, JPEG for F5 and DCT
            if algorithm == 'lsb':
                encoded_img.save(img_io, format='PNG')
                mimetype = 'image/png'
                filename = 'stego-image.png'
            else:
                encoded_img.save(img_io, format='JPEG', quality=95)
                mimetype = 'image/jpeg'
                filename = 'stego-image.jpg'
            img_io.seek(0)
            
            # Send the stego-image back to the user
            return send_file(img_io, mimetype=mimetype, as_attachment=True, download_name=filename)

        # --- Text File Encoding ---
        elif file_type == 'text':
            algorithm = request.form.get('algorithm-encode', 'whitespace')
            content = carrier_file.read().decode('utf-8')
            new_content = encode_message_in_text(content, secret_message, algorithm)
            
            text_io = BytesIO(new_content.encode('utf-8'))
            return send_file(text_io, mimetype='text/plain', as_attachment=True, download_name='stego-text.txt')

        # --- PDF Encoding ---
        elif file_type == 'pdf':
            algorithm = request.form.get('algorithm-encode', 'metadata')
            pdf_content = carrier_file.read()
            encoded_pdf = encode_message_in_pdf(pdf_content, secret_message, algorithm)
            
            pdf_io = BytesIO(encoded_pdf)
            return send_file(pdf_io, mimetype='application/pdf', as_attachment=True, download_name='stego-document.pdf')

    except ValueError as e:
        return f"Encoding Error: {e}", 400
    except Exception as e:
        return f"An unexpected error occurred: {e}", 500

@app.route('/decode', methods=['POST'])
def decode():
    """Handles the decoding request from the form."""
    try:
        stego_file = request.files['stego-file-decode']
        
        if not stego_file or stego_file.filename == '':
            return "Error: No file selected for decoding.", 400

        # Note: We must infer file type or use a separate input for decoding different files.
        # For simplicity, we assume image if the filename ends in common image extensions.
        filename = stego_file.filename.lower()
        
        # --- Image Decoding ---
        if filename.endswith(('.png', '.jpg', '.jpeg', '.bmp')):
            algorithm = request.form.get('algorithm-decode', 'lsb')
            img = Image.open(stego_file.stream)
            decoded_message = decode_message_from_image(img, algorithm)
            
            # Render the index page and pass the decoded message
            return render_template('index.html', decoded_message=decoded_message)

        # --- Text File Decoding ---
        elif filename.endswith('.txt'):
            algorithm = request.form.get('algorithm-decode', 'whitespace')
            content = stego_file.read().decode('utf-8')
            decoded_message = decode_message_from_text(content, algorithm)
            return render_template('index.html', decoded_message=decoded_message)

        # --- PDF Decoding ---
        elif filename.endswith('.pdf'):
            algorithm = request.form.get('algorithm-decode', 'metadata')
            pdf_content = stego_file.read()
            decoded_message = decode_message_from_pdf(pdf_content, algorithm)
            return render_template('index.html', decoded_message=decoded_message)

        else:
            return render_template('index.html', decoded_message="Unsupported file type for decoding.")

    except Exception as e:
        return f"An unexpected error occurred during decoding: {e}", 500

if __name__ == '__main__':
    # When running locally, set debug=True
    app.run(debug=True)