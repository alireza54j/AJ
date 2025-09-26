import numpy as np
import sounddevice as sd
import matplotlib.pyplot as plt
import math

# ------------------------
# نام نت‌ها به فارسی
NOTE_NAMES = ['دو','دو♯/ر♭','ر','ر♯/می♭','می',
              'فا','فا♯/سل♭','سل','سل♯/لا♭',
              'لا','لا♯/سی♭','سی']

SAMPLE_RATE = 44100
BLOCK_SIZE = 2048

# ------------------------
def note_label(midi_num):
    idx = (midi_num + 120) % 12
    octave = midi_num // 12 - 1
    return f"{NOTE_NAMES[idx]} (اکتاو {octave})"

def auto_correlate(buf, rate):
    corr = np.correlate(buf, buf, mode='full')
    corr = corr[len(corr)//2:]
    d = np.diff(corr)
    start = np.nonzero(d > 0)[0]
    if len(start) == 0:
        return -1
    start = start[0]
    peak = np.argmax(corr[start:]) + start
    if peak == 0:
        return -1
    return rate / peak

# ------------------------
# setup نمودار
fig, ax = plt.subplots(figsize=(5,3))
ax.set_xlim(-50, 50)
ax.set_ylim(0, 1)
ax.axvline(0, color='black', linestyle='--')
ax.set_xlabel("سِنت")
ax.set_title("🎵 تیونر (کرن / سری)")

needle, = ax.plot([0,0],[0,1],'r-',linewidth=3)
text_note = ax.text(0, 0.8, "", ha='center', fontsize=14, color='blue')
text_quarter = ax.text(0, 0.6, "", ha='center', fontsize=12, color='green')

plt.ion()
plt.show()

# ------------------------
def process_audio(indata, frames, time, status):
    global needle, text_note, text_quarter
    buf = indata[:,0]
    freq = auto_correlate(buf, SAMPLE_RATE)
    if freq == -1:
        return

    n = 69 + 12 * math.log2(freq / 440.0)
    semitone = round(n)
    cents = round((n - semitone) * 100)
    note = note_label(semitone)

    # ربع‌پرده
    half_step = round(n * 2) / 2
    base = math.floor(half_step)
    quarter = "-"
    if abs(half_step - base - 0.5) < 1e-3:
        quarter = "سُری" if half_step > base else "کُرُن"

    # چاپ در کنسول
    print(f"فرکانس: {freq:.1f} Hz | نت: {note} | {cents:+} سنت | ربع‌پرده: {quarter}")

    # بروزرسانی عقربه
    needle.set_xdata([cents, cents])
    text_note.set_text(note)
    text_quarter.set_text(quarter)
    fig.canvas.draw()
    fig.canvas.flush_events()

# ------------------------
print("🎶 تیونر گرافیکی شروع شد — برای توقف Ctrl+C بزنید.")
with sd.InputStream(channels=1,
                    callback=process_audio,
                    blocksize=BLOCK_SIZE,
                    samplerate=SAMPLE_RATE):
    import time
    while True:
        time.sleep(0.1)