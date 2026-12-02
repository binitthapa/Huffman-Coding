<div align="center">
#
# Multi-Format File & Image Compression Tool

**Full-Stack Lossless (Custom Huffman Coding) & Lossy (8×8 DCT) Compression Engine**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-6.x-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![NumPy](https://img.shields.io/badge/NumPy-Array_Ops-013243?style=for-the-badge&logo=numpy&logoColor=white)](https://numpy.org/)
[![SciPy](https://img.shields.io/badge/SciPy-2D_DCT%2FIDCT-8CAAE6?style=for-the-badge&logo=scipy&logoColor=white)](https://scipy.org/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com/)

[![Tests](https://img.shields.io/badge/Tests-Passing_(TestCase)-2ea44f?style=flat-square)]()
[![Algorithms](https://img.shields.io/badge/Algorithms-Implemented_From_Scratch-blue?style=flat-square)]()

[Overview](#-overview) •
[Engineering Highlights](#-engineering-highlights) •
[Architecture & Algorithms](#-algorithm-architecture) •
[Benchmarks](#-performance-benchmarks) •
[Local Setup](#-local-setup) •
[Testing](#-testing)

</div>

---

## Overview

A full-stack **Django** web application implementing **lossless** and **lossy** data compression algorithms **from scratch**—without relying on built-in compression libraries like `zlib` or `gzip` for the core encoding logic.

Users can upload text files, source code, documents, or images through a responsive drag-and-drop interface, inspect live compression metrics (**Ratio, Size Reduction %, PSNR, Execution Time**), compare original vs. compressed images side-by-side, and restore `.huff` archives bit-for-bit.

| Mode | Core Algorithm | Output | Reversible | Best Suited For |
| :--- | :--- | :--- | :--- | :--- |
| **Lossless** | Custom Huffman Coding + Bit-Packing | `.huff` binary archive | Yes (100% exact) | Text, CSV, JSON, Source Code, Archival |
| **Lossy (Images)** | Manual 8×8 Block 2D DCT + Quantization | Viewable `.jpg` | No (irreversible) | Photographic & Uncompressed Images (`.bmp`, `.png`) |
| **Lossy (Text)** | Whitespace & Blank-Line Normalization | Cleaned `.txt` | No (irreversible) | Plain text size reduction |

---

## Engineering Highlights

- **Zero External Compression Dependencies:** Built the Huffman `Node`, frequency table (`Counter`), min-heap priority queue (`heapq`), prefix-code tree builder, encoder, and decoder from first principles.
- **True Bit-Level Packing:** Packs variable-length Huffman bitstreams into real 8-bit bytes (`bytearray`) with padding metadata, avoiding the 8× size penalty of storing `'0'`/`'1'` characters.
- **Custom Binary `.huff` Framing (`struct`):** Serializes the file extension, compact binary Huffman tree (`0x01` leaf / `0x00` internal node markers), and encoded payload directly into binary headers—eliminating `pickle` overhead for general files.
- **Smart Bypass & Size-Inflation Guard:** Automatically detects already-compressed formats (`.pdf`, `.docx`, `.zip`, `.mp4`, etc.) or cases where Huffman output exceeds original file size, storing raw bytes with a `0xCD` flag so files never grow unnecessarily.
- **Manual JPEG-Style 2D DCT Pipeline:** Implements level-shifting (`-128`), 8×8 block padding/tiling, orthonormal 2D DCT/IDCT per RGB channel (`scipy.fftpack`), and quality-scaled JPEG luminance quantization (`Q = 10–95`).
- **Automated Verification:** Includes `Django TestCase` unit tests verifying lossless bit-packed round-trips, single-symbol edge cases, PSNR math, and HTTP endpoint health.

---
## Screenshots

| Upload & Mode Selection | Metrics & Side-by-Side Comparison |
| :---: | :---: |
| ![Upload UI](screenshots/home-ui.png) | ![Compression Results](screenshots/result.png) | ![Compression Results](screenshots/result2.png) |
## Tech Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python 3.x, Django 6.x |
| **Algorithms & Math** | Custom Huffman (`heapq`, `struct`), NumPy, SciPy (`scipy.fftpack.dct` / `idct`), Pillow (PIL) |
| **Frontend** | HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons, Vanilla JavaScript (Fetch API) |
| **Database & Storage** | SQLite (Django default), Local Media Storage |

---

## Project Structure

```text
Huffman-Coding/
├── myproject/                  # Django project configuration
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── hc_app/                     # Core compression app
│   ├── huffman.py              # Byte-level Huffman encoder, decoder & .huff binary I/O
│   ├── huffman_image.py        # Per-channel RGB lossless image compression & PSNR
│   ├── dct_compress.py         # Manual 8×8 block 2D DCT & JPEG quantization engine
│   ├── views.py                # Upload, compression/decompression routing & downloads
│   ├── urls.py                 # App routes (/, /compress/, /download/...)
│   └── tests.py                # Automated unit & view tests
├── static/
│   ├── css/style.css
│   └── js/script.js            # Drag-and-drop, Fetch API & dynamic metric rendering
├── templates/
│   └── index.html              # Responsive single-page Bootstrap 5 UI
├── manage.py
├── requirements.txt
└── .gitignore
```

---

## Algorithm Architecture

### 1. Lossless Pipeline — Custom Huffman Coding

```mermaid
flowchart LR
    A[Raw Input Bytes] --> B[Frequency Table]
    B --> C[Min-Heap Priority Queue]
    C --> D[Huffman Binary Tree]
    D --> E[Prefix Bit Codes]
    E --> F[Bit-Pack into Bytes]
    F --> G{Size < Original?}
    G -- Yes --> H[Write .huff Flag 0xAB]
    G -- No / Pre-compressed --> I[Store Raw Flag 0xCD]
```

**Custom `.huff` Binary Layout:**
```text
+--------+----------+-------------+----------+--------------+----------+------------------+
| 1 Byte | 2 Bytes  |   N Bytes   | 4 Bytes  |   M Bytes    | 4 Bytes  |     K Bytes      |
|  Flag  | Ext Len  |  Extension  | Tree Len | Binary Tree  | Data Len | Bit-Packed Data  |
+--------+----------+-------------+----------+--------------+----------+------------------+
  Flag: 0xAB = Huffman Compressed | 0xCD = Raw Fallback (bypassed)
  Tree: 0x01 + byte (Leaf)        | 0x00 + left + right (Internal Node)
```

---

### 2. Lossy Image Pipeline — 8×8 Block 2D DCT

```mermaid
flowchart LR
    A[RGB Image] --> B[Split R, G, B Channels]
    B --> C[Pad & Slice into 8×8 Blocks]
    C --> D[Level Shift -128]
    D --> E[2D DCT]
    E --> F[Quantize via Scaled JPEG Matrix]
    F --> G[Dequantize & 2D IDCT]
    G --> H[Shift +128 & Clip 0-255]
    H --> I[Reconstruct RGB & Compute PSNR]
```

**Quality-Scaled Quantization Formula:**
```python
scale = (5000 / quality) if quality < 50 else (200 - 2 * quality)
q_matrix = np.clip(np.floor((JPEG_QUANTIZATION_MATRIX * scale + 50) / 100), 1, 255)
```

---

## Supported Formats & Endpoints

| Mode | Supported Formats |
| :--- | :--- |
| **Lossless (`.huff` output)** | `.txt`, `.csv`, `.json`, `.xml`, `.yaml`, `.md`, `.log`, `.py`, `.js`, `.ts`, `.html`, `.css`, `.c`, `.cpp`, `.java`, `.sql`, `.png`, `.jpg`, `.bmp`, `.webp` *(pre-compressed `.pdf`/`.docx`/`.zip` safely stored via raw flag)* |
| **Lossy (`.jpg` / `.txt`)** | `.jpg`, `.jpeg`, `.png`, `.bmp`, `.webp`, `.txt` |
| **Decompression** | `.huff` (auto-detects compressed vs. raw and file vs. image) |

**Application Routes:**
- `GET /` — Compression web interface
- `POST /compress/` — Processes file upload (`mode=lossless|lossy`, optional `quality=10..95`) and returns JSON metrics + download URLs
- `GET /download/<file_type>/<filename>/` — Streams `original`, `compressed`, or `restored` file

---

## Performance Benchmarks

Measured on real test files using the application's built-in timer and PSNR calculator:

### Lossless Compression (Huffman Coding)
| File Type | Original Size | Compressed Size | Compression Ratio | PSNR | Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `.txt` | 5,487.19 KB | 3,382.10 KB | **1.62×** | — | Strong byte-skew savings |
| `.csv` | 58.39 KB | 28.41 KB | **2.06×** | — | High character repetition |
| `.pdf` | 1,254.21 KB | 1,263.55 KB | 0.99× | — | Pre-compressed internally (handled by smart skip) |
| `.png` | 4,340.78 KB | 13,916.81 KB | 0.31× | **∞ dB** | Exact bit-for-bit restoration |

### Lossy Image Compression (8×8 DCT)
| Sample | Format | Original Size | Compressed Size | Compression Ratio | PSNR | Visual Quality |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| Image 1 | `.bmp` | 1,024.00 KB | 24.09 KB | **42.50×** | 32.31 dB | Good (uncompressed source) |
| Image 2 | `.png` | 219.30 KB | 31.86 KB | **6.88×** | 39.11 dB | High |
| Image 3 | `.jpg` | 2,271.56 KB | 855.77 KB | **2.65×** | 48.87 dB | Near-original |
| Image 4 | `.webp` | 198.38 KB | 157.43 KB | **1.26×** | 28.10 dB | Acceptable |

---

## Local Setup

### 1. Clone the repository
```bash
git clone https://github.com/binitthapa/Huffman-Coding.git
cd Huffman-Coding
```

### 2. Create and activate a virtual environment
```bash
python -m venv env

# Windows (PowerShell / CMD)
env\Scripts\activate

# macOS / Linux
source env/bin/activate
```

### 3. Install dependencies & initialize database
```bash
pip install -r requirements.txt
python manage.py migrate
```
*(Upload/output directories inside `media/` are created automatically at runtime.)*

### 4. Start the development server
```bash
python manage.py runserver
```
Open **http://127.0.0.1:8000/** in your browser.

---

## Testing

Run the automated test suite (`hc_app/tests.py`) covering Huffman bit-packed round-trip integrity, single-byte edge cases, PSNR calculation, and home view rendering:

```bash
python manage.py test
```

---

## Future Improvements

- Combine **LZ77 + Huffman (DEFLATE)** for higher compression ratios on binary files
- Add **RGB $\rightarrow$ YCbCr** color-space conversion and chroma subsampling for standard JPEG parity
- Add **batch multi-file compression** and ZIP bundle downloads

---

## Author

**Binit Thapa**  
*BSc.CSIT Undergraduate (Tribhuvan University) | Python & Django Backend Developer*

- **GitHub:** [@binitthapa](https://github.com/binitthapa)
- **LinkedIn:** [linkedin.com/in/binit-thapa](https://www.linkedin.com/in/binit-thapa/)
- **Email:** binitthapa01@gmail.com