import bmp_io
from typing import NamedTuple, Optional

# Setiap N yaitu satu kelempok, contohnya N = 2, 1 untuk background dengan warna solid, dan 1 untuk warna objek
# (terkadang perlu lebih banyak, karena objek memiliki warna yang gradasi)
N_COUNT = 2

input_img = bmp_io.baca_bmp("pisang.bmp")
input_grayscale_pixels: list[list[int]]
if input_img.mode == "rgb":
    input_grayscale_pixels = bmp_io.konversi_citra_grayscale(input_img)
else:
    input_grayscale_pixels = input_img.pixels
input_grayscale_img = bmp_io.CitraGrayscale(
    input_img.w, input_img.h, input_grayscale_pixels, input_img.maks
)


# 1. Cari intensitas maksimum dan minimum yang digunakan dalam citra.
min_intensity, max_intensity = (
    input_grayscale_pixels[0][0],
    input_grayscale_pixels[0][0],
)
for pixel_row in input_grayscale_pixels:
    for intensity in pixel_row:
        if intensity > max_intensity:
            max_intensity = intensity
        elif intensity < min_intensity:
            min_intensity = intensity


# 2. Dari intensitas minimum ke maksimum dilakukan pembagian sejumlah N.
# N ini menentukan jumlah objek yang diharapkan ada pada gambar.
class PixelCoordinates(NamedTuple):
    x: int
    y: int


class Cluster(NamedTuple):
    pixels_in_cluster: list[PixelCoordinates]
    intensity_range_min: int
    intensity_range_max: int


clusters: list[Cluster] = []
width_per_cluster = (max_intensity - min_intensity + 1) // N_COUNT

for i in range(N_COUNT):
    clusters.append(
        Cluster(
            intensity_range_min=min_intensity + i * width_per_cluster,
            intensity_range_max=min_intensity + (i + 1) * width_per_cluster,
            pixels_in_cluster=[],
        )
    )


# 3. Setelah dilakukan pembagian, histogram akan terbagi menjadi bagian-bagian yang disebut
# cluster (kelompok). Kemudian pada citra dilakukan penelusuran untuk seluruh titik, setiap
# titik akan digrupkan ke cluster terdekat sehingga hasil akhir dari proses ini adalah jumlah
# warna pada gambar menjadi N.
prev: Optional[Cluster] = None
for y, pixel_row in enumerate(input_grayscale_pixels):
    for x, intensity in enumerate(pixel_row):
        nearest_cluster: Cluster = clusters[1]
        for cluster in clusters:
            is_intensity_in_cluster_range = (
                intensity >= cluster.intensity_range_min
                and intensity <= cluster.intensity_range_max
            )
            if is_intensity_in_cluster_range:
                nearest_cluster = cluster
        nearest_cluster.pixels_in_cluster.append(PixelCoordinates(x, y))


# 4. Cari hasil rata-rata / mean dari seluruh titik pada setiap cluster, kemudian mengganti warna
# seluruh titik dalam cluster-cluster tersebut dengan rata-rata dari cluster masing-masing.
output_pixels: list[list[int]] = []
for _ in range(input_img.h):
    output_pixels.append([0] * input_img.w)

for cluster in clusters:
    intensity_sum = 0
    for pixel_coordinates in cluster.pixels_in_cluster:
        intensity_sum += input_grayscale_pixels[pixel_coordinates.y][
            pixel_coordinates.x
        ]
    mean_intensity = intensity_sum // len(cluster.pixels_in_cluster)

    for pixel_coordinates in cluster.pixels_in_cluster:
        output_pixels[pixel_coordinates.y][pixel_coordinates.x] = mean_intensity

output_img = bmp_io.CitraGrayscale(
    input_img.w, input_img.h, output_pixels, input_img.maks
)
bmp_io.simpan_hasil(
    sebelum=[("pisang.bmp", input_img), ("Grayscaled", input_grayscale_img)],
    sesudah=[(f"N={N_COUNT}", output_img)],
)
