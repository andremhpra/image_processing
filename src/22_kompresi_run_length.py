import bmp_io

input_img = bmp_io.baca_bmp("sample.bmp")
input_grayscale_pixels: list[list[int]]
if input_img.mode == "rgb":
    input_grayscale_pixels = bmp_io.konversi_citra_grayscale(input_img)
else:
    input_grayscale_pixels = input_img.pixels


compressed: list[int] = []
last_intensity = input_grayscale_pixels[0][0]
run_length = 0
for pixel_row in input_grayscale_pixels:
    for intensity in pixel_row:
        if intensity == last_intensity:
            run_length += 1
        else:
            compressed.append(last_intensity)
            compressed.append(run_length)

            last_intensity = intensity
            run_length = 1
compressed.append(last_intensity)
compressed.append(run_length)


value_count_uncompressed = input_img.w * input_img.h
print(f"Jumlah nilai sebelum kompresi: {value_count_uncompressed:,}")

value_count_compressed = len(compressed)
print(f"Jumlah nilai setelah kompresi: {value_count_compressed:,}")

compressed_ratio_percent = 100 - (
    value_count_compressed / value_count_uncompressed * 100
)
print(f"Rasio kompresi: {compressed_ratio_percent:.2f}%")
