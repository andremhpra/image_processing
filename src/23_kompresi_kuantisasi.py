import bmp_io

N_COUNT = 5

input_img = bmp_io.baca_bmp("sample.bmp")
input_grayscale_pixels: list[list[int]]
if input_img.mode == "rgb":
    input_grayscale_pixels = bmp_io.konversi_citra_grayscale(input_img)
else:
    input_grayscale_pixels = input_img.pixels


# Get pixel count for every used intensities,
# to later group by `total pixels // N_COUNT`.
histogram: dict[int, int] = {}
for pixel_row in input_grayscale_pixels:
    for intensity in pixel_row:
        histogram[intensity] = histogram.get(intensity, 0) + 1

# Quantitize.
used_intensities = sorted(histogram)
group_count = min(N_COUNT, len(used_intensities))
total_pixel = input_img.w * input_img.h
pixels_per_group = total_pixel / group_count

input_intensity_to_quantizied_intensity: dict[int, int] = {}
current_group_count = 0
current_group_intensity = 0
for index, intensity in enumerate(used_intensities):
    pixel_count = histogram[intensity]
    diff_with_add = (current_group_count + pixel_count) - pixels_per_group
    diff_no_add = current_group_count - pixels_per_group

    is_group_empty = current_group_count == 0
    is_last_group = current_group_intensity == group_count - 1

    intensities_left_after = len(used_intensities) - index - 1
    groups_left_after = group_count - 1 - current_group_intensity
    enough_intensities_left = intensities_left_after >= groups_left_after

    if (
        is_group_empty
        or is_last_group
        or (abs(diff_with_add) <= abs(diff_no_add) and enough_intensities_left)
    ):
        # Add the intensity to the current group.
        input_intensity_to_quantizied_intensity[intensity] = current_group_intensity
        current_group_count += pixel_count
    else:
        # Start the next group with this intensity as the first member.
        current_group_intensity += 1
        input_intensity_to_quantizied_intensity[intensity] = current_group_intensity
        current_group_count = pixel_count


# Convert `input_img` pixels to the quantized intensities.
output_pixels: list[list[int]] = []
for input_pixel_row in input_grayscale_pixels:
    output_pixel_row: list[int] = []
    for input_intensity in input_pixel_row:
        output_pixel_row.append(
            input_intensity_to_quantizied_intensity[input_intensity]
        )
    output_pixels.append(output_pixel_row)


output_img = bmp_io.CitraGrayscale(input_img.w, input_img.h, output_pixels, group_count)

bit_count_uncompressed = input_img.w * input_img.h * input_img.maks.bit_length()
bit_count_compressed = input_img.w * input_img.h * group_count.bit_length()
compressed_ratio_percent = 100 - (bit_count_compressed / bit_count_uncompressed * 100)

input_grayscale_img = bmp_io.CitraGrayscale(
    input_img.w, input_img.h, input_grayscale_pixels, input_img.maks
)
bmp_io.simpan_hasil(
    [("sample.bmp", input_img), ("grayscaled", input_grayscale_img)],
    [
        (
            f"quantized, N = {group_count}, rasio kompresi {compressed_ratio_percent:.2f}%",
            output_img,
        )
    ],
)
