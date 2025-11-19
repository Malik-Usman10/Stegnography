# 🔐 Steganography Communicator

A powerful web-based steganography tool that allows you to hide secret messages within images, text files, and PDFs. Built with Flask and advanced image processing algorithms.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

### 🖼️ Multiple Steganography Algorithms for Images

- **LSB (Least Significant Bit)** - Fast and efficient, perfect for PNG images
- **F5 Algorithm** - JPEG-resilient with DCT coefficient modulation
- **DCT (Discrete Cosine Transform)** - Robust to compression and image processing

### 📝 Text Steganography Algorithms

- **Whitespace Encoding** - Uses spaces and tabs at line ends (invisible)
- **Zero-Width Unicode** - Embeds invisible Unicode characters between words
- **Synonym Substitution** - Replaces words with synonyms to encode data semantically

### 📄 PDF Steganography Algorithms

- **Metadata + Comments** - Hides data in PDF metadata fields and properties
- **Invisible Text Layer** - Embeds white text on white background (undetectable visually)
- **Object Stream Manipulation** - Stores data in PDF internal structure

### 📁 Multi-Format Support

- **Images**: PNG, JPG, JPEG, BMP
- **Text Files**: .txt with three different algorithms
- **PDF Files**: .pdf with three different algorithms

### 🎨 Modern UI

- Clean, dark-themed interface built with Tailwind CSS
- Intuitive tab-based navigation (Encode/Decode)
- Real-time file selection feedback
- Responsive design for all devices

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd Stegno-Tool
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

4. Open your browser and navigate to:
```
http://localhost:5000
```

## 📖 Usage

### Encoding a Message

1. Select the **Encode** tab
2. Choose your carrier type (Image, Text, or PDF)
3. For images, select the steganography algorithm:
   - **LSB**: Best for PNG, fast processing
   - **F5**: Best for JPEG, compression-resistant
   - **DCT**: High quality, robust to image processing
4. Upload your carrier file
5. Enter your secret message
6. Click "Encode Message and Download File"
7. Save the generated stego-file

### Decoding a Message

1. Select the **Decode** tab
2. Upload the stego-file
3. For images, select the algorithm that was used for encoding
4. Click "Decode Message from File"
5. Your secret message will appear in the text area

## 🔬 Algorithm Details

### Image Algorithms

#### LSB (Least Significant Bit)

- **How it works**: Modifies the least significant bit of each RGB color channel
- **Pros**: Fast, high capacity, imperceptible changes
- **Cons**: Not resilient to compression or image modifications
- **Best for**: PNG images, quick encoding/decoding

#### F5 Algorithm

- **How it works**: Embeds data in DCT coefficients using quantization and parity
- **Pros**: Resilient to JPEG compression, works in frequency domain
- **Cons**: Moderate capacity, more complex
- **Best for**: JPEG images, when compression resistance is needed

#### DCT (Discrete Cosine Transform)

- **How it works**: Embeds data in mid-frequency DCT coefficients using quantization
- **Pros**: Robust to compression and image processing, high quality preservation
- **Cons**: More computationally intensive
- **Best for**: High-quality images requiring robustness

### Text Algorithms

#### Whitespace Encoding

- **How it works**: Uses spaces (0) and tabs (1) at the end of lines to encode binary data
- **Pros**: Completely invisible in normal text editors, high capacity
- **Cons**: Can be removed by text processors that strip trailing whitespace
- **Best for**: Plain text files, code files, when invisibility is key

#### Zero-Width Unicode

- **How it works**: Inserts zero-width Unicode characters (U+200B, U+200C) between words
- **Pros**: Undetectable by visual inspection, survives copy-paste
- **Cons**: May be stripped by some text processors, lower capacity
- **Best for**: Text that will be copied/pasted, web content

#### Synonym Substitution

- **How it works**: Replaces words with synonyms where each synonym represents 2 bits
- **Pros**: Survives all text processing, semantic steganography
- **Cons**: Changes text meaning slightly, requires synonym dictionary, lowest capacity
- **Best for**: Natural language text, when robustness is critical

### PDF Algorithms

#### Metadata + Comments

- **How it works**: Stores message in PDF metadata fields (Subject, Keywords, Creator)
- **Pros**: Simple, preserved by most PDF tools, good capacity
- **Cons**: Can be viewed in document properties, may be stripped by some tools
- **Best for**: Quick embedding, when metadata inspection is unlikely

#### Invisible Text Layer

- **How it works**: Overlays white text on white background using reportlab
- **Pros**: Survives viewing and printing, extractable with text tools
- **Cons**: Can be detected by text extraction, may affect file size
- **Best for**: Documents that will be viewed but not analyzed

#### Object Stream Manipulation

- **How it works**: Embeds data in PDF internal structure using custom fields
- **Pros**: Most robust, survives most PDF operations, hard to detect
- **Cons**: Requires PDF structure knowledge, may not survive all PDF editors
- **Best for**: Maximum security, when document will be processed

## 📂 Project Structure

```
Stegno-Tool/
├── app.py                      # Flask application and routes
├── modules/
│   ├── image_stegno.py        # Image steganography algorithms
│   ├── text_stegno.py         # Text file steganography
│   └── pdf_stegno.py          # PDF steganography (placeholder)
├── templates/
│   └── index.html             # Main web interface
├── static/
│   └── style.css              # Custom styles
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🛠️ Technical Stack

- **Backend**: Flask (Python web framework)
- **Image Processing**: Pillow (PIL), NumPy, SciPy
- **PDF Processing**: PyPDF2, ReportLab
- **Frontend**: HTML5, Tailwind CSS, Vanilla JavaScript
- **Algorithms**: Custom implementations of LSB, F5, DCT, and various text/PDF methods

## 🔒 Security Notes

- This tool is for educational and legitimate privacy purposes only
- Always use strong, unique messages for sensitive communications
- The security of steganography relies on the secrecy of the method and the carrier file
- F5 and DCT algorithms provide better security against steganalysis

## 🎯 Use Cases

- **Secure Communication**: Hide sensitive messages in innocent-looking images
- **Digital Watermarking**: Embed copyright information in images
- **Data Exfiltration Testing**: Security professionals testing data loss prevention
- **Educational**: Learn about steganography and information hiding techniques

## 🔮 Future Enhancements

- [ ] Advanced PDF steganography implementation
- [ ] Audio file steganography support
- [ ] Video steganography
- [ ] Password protection for encoded messages
- [ ] Batch processing for multiple files
- [ ] Custom algorithm parameters
- [ ] Steganalysis detection tools

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

This tool is provided for educational and research purposes only. Users are responsible for ensuring their use complies with applicable laws and regulations. The authors are not responsible for any misuse of this software.

## 📧 Contact

For questions, suggestions, or issues, please open an issue on GitHub.

---

**Made with ❤️ for privacy and security enthusiasts**
