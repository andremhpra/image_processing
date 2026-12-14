import bmp_io
from typing import NamedTuple, Optional
from dataclasses import dataclass

input_img = bmp_io.baca_bmp("sample.bmp")
input_grayscale_pixels: list[list[int]]
if input_img.mode == "rgb":
    input_grayscale_pixels = bmp_io.konversi_citra_grayscale(input_img)
else:
    input_grayscale_pixels = input_img.pixels


@dataclass
class TreeNode:
    k: str
    nk: int
    left: Optional[TreeNode]
    right: Optional[TreeNode]


# DEBUG: Untuk menghitung rasio kompresi.
intensity_pixel_count: dict[int, int] = {}

nodes: list[TreeNode] = []
for pixel_row in input_grayscale_pixels:
    for k in pixel_row:
        intensity_pixel_count[k] = intensity_pixel_count.get(k, 0) + 1

        found_node = False
        for node in nodes:
            if int(node.k) == k:
                node.nk += 1
                found_node = True
                break
        if not found_node:
            nodes.append(TreeNode(k=str(k), nk=1, left=None, right=None))


# 3. Ulangi langkah 1 dan 2 sampai tersisa 1 pohon biner.
while len(nodes) > 1:
    # 1. Urutkan secara menaik nilai keabuan berdasarkan frekuensi kemunculannya atau peluang
    # kumunculan yaitu frekuensi kemunculan dibagi dengan jumlah piksel dalam citra
    # (pk = nk/n). Setiap nilai keabuan dinyatakan sebagai pohon bersimpul tunggal dan setiap
    # simpul diassign dengan frekuensi kemunculan nilai keabuan tersebut.
    nodes.sort(key=lambda node: node.nk)

    # 2. Gabung 2 buah pohon yang mempunyai frekuensi kemunculan paling kecil pada sebuah
    # akar. Akar mempunyai frekuensi yang merupakan jumlah dari frekuensi 2 pohon
    # penyusunnya.
    # Perhatikan : frekuensi dengan nilai lebih kecil diletakkan di sisi kiri
    left = nodes.pop(0)
    right = nodes.pop(0)
    new_root = TreeNode(
        k=left.k + right.k, nk=left.nk + right.nk, left=left, right=right
    )
    nodes.insert(0, new_root)

root = nodes[0]


# Langkah 4 : Beri label 0 untuk sisi kiri, sisi kanan label 1
# Langkah 5 : Telusuri pohon biner dari akar ke daun untuk menentukan kode Huffman yang
# sesuai dengan derajat keabuan.
intensity_binary_code_strings: dict[int, str] = {}


def explore_node(node: TreeNode, current_code: str) -> None:
    if node.left is None or node.right is None:
        intensity_binary_code_strings[int(node.k)] = current_code
        return
    explore_node(node.left, current_code=current_code + "0")
    explore_node(node.right, current_code=current_code + "1")


explore_node(root, "")


# Hasil
print(f"Kode biner untuk setiap intensitas warna dalam sample.bmp:")
for intensity, code_string in intensity_binary_code_strings.items():
    print(f"{intensity} = {code_string}")
print()

bit_count_uncompressed = input_img.w * input_img.h * input_img.maks.bit_length()
print(f"Jumlah bit sebelum kompresi: {bit_count_uncompressed:,} bit(s)")

bit_count_compressed = 0
for intensity, code_string in intensity_binary_code_strings.items():
    bit_count_compressed += intensity_pixel_count[intensity] * len(code_string)
print(f"Jumlah bit setelah kompresi: {bit_count_compressed:,} bit(s)")

compressed_ratio_percent = 100 - (bit_count_compressed / bit_count_uncompressed * 100)
print(f"Rasio kompresi: {compressed_ratio_percent:.2f}%")
