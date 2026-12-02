import numpy as np
from django.test import TestCase
from hc_app.huffman import (
    build_frequency_table,
    build_priority_queue,
    build_huffman_tree,
    generate_codes,
    encode_text,
    decode_text,
    pad_encoded_text,
    get_byte_array,
    bytes_to_bitstring,
    remove_padding,
)
from hc_app.dct_compress import calculate_psnr


class CompressionTests(TestCase):
    def test_huffman_bitpacked_roundtrip_is_lossless(self):
        sample = b"SewaBook & Huffman Compression Test 111222333!!!"
        data = list(sample)

        freq = build_frequency_table(data)
        heap = build_priority_queue(freq)
        root = build_huffman_tree(heap)
        codes = generate_codes(root)
        encoded = encode_text(data, codes)

        packed = bytes(get_byte_array(pad_encoded_text(encoded)))
        unpacked = remove_padding(bytes_to_bitstring(packed))
        decoded = bytes(decode_text(unpacked, root))

        self.assertEqual(decoded, sample)

    def test_huffman_single_unique_byte_edge_case(self):
        sample = b"AAAAAAAAAA"
        data = list(sample)

        freq = build_frequency_table(data)
        heap = build_priority_queue(freq)
        root = build_huffman_tree(heap)
        codes = generate_codes(root)
        encoded = encode_text(data, codes)
        decoded = bytes(decode_text(encoded, root))

        self.assertEqual(decoded, sample)

    def test_psnr_identical_images_returns_infinity(self):
        img = np.full((8, 8, 3), 128, dtype=np.uint8)
        self.assertEqual(calculate_psnr(img, img), float("inf"))

    def test_home_page_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)