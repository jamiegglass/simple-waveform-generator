import numpy as np
import scipy.io.wavfile as wav

def interpolate_linearly(wave_table, index):
    truncated_index = int(np.floor(index))
    next_index = (truncated_index + 1) % wave_table.shape[0]

    next_index_weight = index - truncated_index
    truncated_index_weight = 1 - next_index_weight

    return truncated_index_weight * wave_table[truncated_index] + next_index_weight * wave_table[next_index]

# Fade in / fade out to reduce clicks on playback

def fade_in_out(signal, fade_length=1000):
    fade_in = (1 - np.cos(np.linspace(0, np.pi, fade_length))) * 0.5
    fade_out = np.flip(fade_in)

    signal[:fade_length] = np.multiply(fade_in, signal[:fade_length])
    signal[-fade_length:] = np.multiply(fade_out, signal[-fade_length:])

    return signal

# Waveform functions
def sawtooth(x):
    return (x + np.pi) / np.pi % 2 - 1

def sine_wave(x):
    return np.sin(x)

def square_wave(x):
    return np.sign(np.sin(x))

def triangle_wave(x):
    return 2 * np.abs(2 * (x / (2 * np.pi) - np.floor(x / (2 * np.pi) + 0.5))) - 1

# Main function
def main():
    sample_rate = 44100
    t = 3
    f = 440

    # Prompt user for waveform selection
    waveform_choice = input("Choose a waveform (sine, sawtooth, square, triangle): ").strip().lower()

    # Select waveform function
    if waveform_choice == "sine":
        waveform = sine_wave
    elif waveform_choice == "sawtooth":
        waveform = sawtooth
    elif waveform_choice == "square":
        waveform = square_wave
    elif waveform_choice == "triangle":
        waveform = triangle_wave
    else:
        print("Invalid choice. Defaulting to sine wave.")
        waveform = sine_wave
        waveform_choice = "sine"

    print(f"Using a {waveform_choice} wave at {f} Hz.")

    # Prompt user for file name
    user_filename = input("Enter a name for the output file (without extension): ").strip()
    if not user_filename:
        user_filename = f"{waveform_choice}_{f}Hz"
    filename = f"{user_filename}.wav"

    wavetable_length = 64
    wave_table = np.zeros((wavetable_length,))

    for n in range(wavetable_length):
        wave_table[n] = waveform(2 * np.pi * n / wavetable_length)

    output = np.zeros((t * sample_rate,))
    index = 0
    index_increment = f * wavetable_length / sample_rate

    for n in range(output.shape[0]):
        output[n] = interpolate_linearly(wave_table, index)
        index += index_increment
        index %= wavetable_length

    gain = -20
    amplitude = 10 ** (gain / 20)
    output *= amplitude

    output = fade_in_out(output)

    wav.write(filename, sample_rate, output.astype(np.float32))
    print(f"File created: {filename}")

    make_new = input("Do you want to synthesize a new wavetable? (y/n): ").strip().lower()
    if make_new in ['y', 'yes']:
        main()

main()
