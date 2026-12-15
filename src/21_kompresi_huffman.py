import bmp_io
from typing import Optional
from dataclasses import dataclass

NAMA_FILE = "UAS_huffman.bmp"
MAKS_WARNA_DITAMPILKAN = 20

input_img = bmp_io.baca_bmp(NAMA_FILE)

# Setiap kanal diperlakukan seperti citra grayscale tersendiri.
channels: list[tuple[str, list[list[int]]]]
if input_img.mode == "rgb":
    channels = [
        ("R", bmp_io.ambil_warna(input_img.pixels, input_img.w, input_img.h, 0)),
        ("G", bmp_io.ambil_warna(input_img.pixels, input_img.w, input_img.h, 1)),
        ("B", bmp_io.ambil_warna(input_img.pixels, input_img.w, input_img.h, 2)),
    ]
else:
    channels = [("Abu", input_img.pixels)]


@dataclass
class TreeNode:
    k: str
    nk: int
    left: Optional["TreeNode"]
    right: Optional["TreeNode"]


def huffman_codes(
    channel_pixels: list[list[int]],
) -> tuple[dict[int, str], dict[int, int]]:
    """Membuat kode Huffman untuk satu kanal. Mengembalikan (kode, histogram)."""
    histogram: dict[int, int] = {}
    for pixel_row in channel_pixels:
        for k in pixel_row:
            histogram[k] = histogram.get(k, 0) + 1

    nodes: list[TreeNode] = []
    for intensity, pixel_count in histogram.items():
        nodes.append(TreeNode(k=str(intensity), nk=pixel_count, left=None, right=None))

    # 3. Ulangi langkah 1 dan 2 sampai tersisa 1 pohon biner.
    while len(nodes) > 1:
        # 1. Urutkan secara menaik berdasarkan frekuensi kemunculan.
        nodes.sort(key=lambda node: node.nk)

        # 2. Gabung 2 pohon dengan frekuensi terkecil; yang lebih kecil di kiri.
        left = nodes.pop(0)
        right = nodes.pop(0)
        new_root = TreeNode(
            k=left.k + right.k, nk=left.nk + right.nk, left=left, right=right
        )
        nodes.insert(0, new_root)

    root = nodes[0]

    # Langkah 4 : Beri label 0 untuk sisi kiri, sisi kanan label 1
    # Langkah 5 : Telusuri pohon biner dari akar ke daun.
    codes: dict[int, str] = {}

    def explore_node(node: TreeNode, current_code: str) -> None:
        if node.left is None or node.right is None:
            # "0" jika kanal hanya punya 1 intensitas (akar langsung daun)
            codes[int(node.k)] = current_code or "0"
            return
        explore_node(node.left, current_code=current_code + "0")
        explore_node(node.right, current_code=current_code + "1")

    explore_node(root, "")
    return codes, histogram


# Buat pohon dan kode Huffman untuk setiap kanal secara terpisah.
input_max_intensity_character_count = len(str(input_img.maks))
channel_codes: list[dict[int, str]] = []
bit_count_compressed = 0
for channel_name, channel_pixels in channels:
    codes, histogram = huffman_codes(channel_pixels)
    channel_codes.append(codes)

    print(f"Kode Huffman kanal {channel_name} ({len(codes)} intensitas):")
    for intensity, code_string in sorted(codes.items(), key=lambda item: len(item[1])):
        print(f"{intensity:>{input_max_intensity_character_count}} = {code_string}")
    print()

    for intensity, code_string in codes.items():
        bit_count_compressed += histogram[intensity] * len(code_string)


# Kode untuk setiap warna, untuk gambar RGB: kode R + kode G + kode B; untuk gambar Grayscale: kode intensitas.
color_histogram: dict[tuple[int, int, int] | tuple[int], int] = {}
for pixel_row in input_img.pixels:
    for pixel in pixel_row:
        color = pixel if isinstance(pixel, tuple) else (pixel,)
        color_histogram[color] = color_histogram.get(color, 0) + 1

print(f"Kode untuk setiap warna dalam {NAMA_FILE} ({len(color_histogram)} warna):")
most_common_colors = sorted(
    color_histogram.items(), key=lambda item: item[1], reverse=True
)
for color, pixel_count in most_common_colors[:MAKS_WARNA_DITAMPILKAN]:
    parts = [channel_codes[i][color[i]] for i in range(len(color))]
    combined = " + ".join(parts)
    print(
        f"{color} {pixel_count:,} piksel = {combined} = {''.join(parts)} ({sum(len(p) for p in parts)} bit)"
    )
if len(most_common_colors) > MAKS_WARNA_DITAMPILKAN:
    print(f"...{len(most_common_colors) - MAKS_WARNA_DITAMPILKAN:,} warna lainnya")
print()


# Hasil
bit_count_uncompressed = (
    input_img.w * input_img.h * len(channels) * input_img.maks.bit_length()
)
print(f"Jumlah bit sebelum kompresi: {bit_count_uncompressed:,} bit(s)")
print(f"Jumlah bit setelah kompresi: {bit_count_compressed:,} bit(s)")

compressed_ratio_percent = 100 - (bit_count_compressed / bit_count_uncompressed * 100)
print(f"Rasio kompresi: {compressed_ratio_percent:.2f}%")
