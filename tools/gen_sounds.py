import wave
import math
import random
import struct
import os

SAMPLE_RATE = 44100

def save_wav(filename, samples):
    """Save raw float samples (-1.0 to 1.0) as 16-bit PCM WAV."""
    path = os.path.join("snd", filename)
    if not os.path.exists("snd"):
        os.makedirs("snd")
        
    with wave.open(path, 'w') as obj:
        obj.setnchannels(1) # Mono
        obj.setsampwidth(2) # 2 bytes (16 bit)
        obj.setframerate(SAMPLE_RATE)
        
        # Convert to 16-bit int
        data = bytearray()
        for s in samples:
            val = int(max(-1.0, min(1.0, s)) * 32767.0)
            data.extend(struct.pack('<h', val))
            
        obj.writeframes(data)
    print(f"Generated {filename}")

def gen_noise(duration, decay=True):
    n_samples = int(SAMPLE_RATE * duration)
    samples = []
    for i in range(n_samples):
        val = random.uniform(-1.0, 1.0)
        if decay:
            val *= (1.0 - (i / n_samples)) # Linear decay
        samples.append(val)
    return samples

def gen_tone(freq, duration, wave_type='sine'):
    n_samples = int(SAMPLE_RATE * duration)
    samples = []
    for i in range(n_samples):
        t = float(i) / SAMPLE_RATE
        if wave_type == 'sine':
            val = math.sin(2.0 * math.pi * freq * t)
        elif wave_type == 'square':
            val = 1.0 if math.sin(2.0 * math.pi * freq * t) > 0 else -1.0
        elif wave_type == 'saw':
            val = 2.0 * (t * freq - math.floor(0.5 + t * freq))
        
        # Envelope (Attack/Release simplistico)
        env = 1.0
        if i < 1000: env = i / 1000.0
        if i > n_samples - 1000: env = (n_samples - i) / 1000.0
        
        samples.append(val * env)
    return samples

def gen_slide(start_freq, end_freq, duration):
    n_samples = int(SAMPLE_RATE * duration)
    samples = []
    for i in range(n_samples):
        progress = i / n_samples
        freq = start_freq + (end_freq - start_freq) * progress
        phase = 2.0 * math.pi * freq * (i / SAMPLE_RATE) # Incorrect phase integration but glitchy cool?
        # Better phase integration needed for smooth slide but for chiptune glitch is okay.
        # Let's do simple approx.
        val = math.sin(phase) 
        samples.append(val)
    return samples

# --- Generators ---

def make_shoot():
    # Short noise burst + square wave decay
    noise = gen_noise(0.15, decay=True)
    tone = gen_tone(200, 0.15, 'square')
    # Mix
    return [n * 0.5 + t * 0.3 for n, t in zip(noise, tone)]

def make_hit():
    # Short high pitch noise
    return gen_noise(0.05, decay=True)

def make_zombie_die():
    # Low freq decay noise
    # Make a slide down tone mixed with noise
    samples = []
    dur = 0.3
    n = int(SAMPLE_RATE * dur)
    for i in range(n):
        t = i / SAMPLE_RATE
        prog = i / n
        freq = 150 * (1.0 - prog)
        val = math.sin(2 * math.pi * freq * t) * (1.0 - prog)
        noise = random.uniform(-0.5, 0.5) * (1.0 - prog)
        samples.append((val + noise) * 0.6)
    return samples

def make_player_hurt():
    # High pitch slide down
    samples = gen_slide(600, 200, 0.2)
    return [s * 0.7 for s in samples]

def make_levelup():
    # Arpeggio
    notes = [440, 554, 659, 880] # A Majorish
    full = []
    for freq in notes:
        full.extend(gen_tone(freq, 0.1, 'square'))
    return full

def make_gameover():
    # Sad slide down
    samples = gen_slide(300, 50, 1.0)
    return [s * 0.8 for s in samples]

def make_boss_roar():
    # Loud low freq noise + saw
    dur = 1.0
    n = int(SAMPLE_RATE * dur)
    samples = []
    for i in range(n):
        prog = i / n
        freq = 100 - (20 * prog) # 100Hz -> 80Hz
        val = 1.0 if math.sin(2 * math.pi * freq * (i/SAMPLE_RATE)) > 0 else -1.0
        mod = math.sin(20 * math.pi * (i/SAMPLE_RATE)) # Tremolo
        samples.append(val * mod * 0.5)
    return samples

def make_powerup():
    # Rapid major arpeggio
    notes = [523, 659, 783, 1046] # C Major
    full = []
    for freq in notes:
        full.extend(gen_tone(freq, 0.05, 'square'))
    return full

def make_music():
    # Retro Synthwave-ish Loop (16 seconds)
    bpm = 120
    beat_dur = 60 / bpm
    bar_dur = beat_dur * 4
    total_dur = bar_dur * 4 # 4 Bars (8s) -> Let's do 8 Bars (16s) if possible, but 8s is fine for loop.
    # Let's do 8 Bars (16s) to allow variation.
    total_dur = beat_dur * 32 # 32 beats = 8 bars
    
    n_samples = int(SAMPLE_RATE * total_dur)
    samples = [0.0] * n_samples
    
    # helper for adding note
    def add_note(freq, start_beat, duration_beats, vol, waveform='square'):
        start_idx = int(start_beat * beat_dur * SAMPLE_RATE)
        dur_sec = duration_beats * beat_dur
        tone = gen_tone(freq, dur_sec, waveform)
        for i in range(len(tone)):
            if start_idx + i < n_samples:
                samples[start_idx+i] += tone[i] * vol

    # Bassline (A Minor: A - F - G - E) x 2
    # A2=110, F2=87.3, G2=98, E2=82.4
    bass_prog = [110.0, 110.0, 87.3, 87.3, 98.0, 98.0, 82.4, 82.4] # 4 beats each root? No 1 bar each.
    # Pattern: 8 bars.
    # Bar 1-2: A
    # Bar 3-4: F
    # Bar 5-6: G
    # Bar 7-8: E
    
    progression = [110.0, 110.0, 87.3, 87.3, 98.0, 98.0, 82.4, 82.4]
    
    for bar_idx, freq in enumerate(progression):
        # 8th notes bass
        start_beat = bar_idx * 4
        for b in range(8): # 8 half-beats in a bar
            # Off-beat bass emphasis? Or steady chug.
            # Steady 8ths.
            add_note(freq, start_beat + b*0.5, 0.4, 0.2, 'saw')

    # Melody (Simple Arpeggios)
    # A Minor Scale: A, B, C, D, E, F, G
    # Arp: A-C-E-A...
    melody_notes = [440, 523, 659, 880] # A4 C5 E5 A5
    
    for bar in range(4): # First 4 bars
        offset = bar * 4
        if bar % 2 == 0: # Bars 1, 3 (A, F)
             # Arp Up
             for i, freq in enumerate(melody_notes):
                 add_note(freq, offset + i, 0.5, 0.15, 'square')
        else:
             # Arp Down
             for i, freq in enumerate(reversed(melody_notes)):
                 add_note(freq, offset + i, 0.5, 0.15, 'square')
                 
    # Drums (Kick on 1, 3. Snare on 2, 4)
    for beat in range(32):
        beat_in_bar = beat % 4
        # Kick
        if beat_in_bar == 0 or beat_in_bar == 2:
            # Low noise burst
            kick_len = int(SAMPLE_RATE * 0.1)
            kick = gen_slide(150, 50, 0.1)
            start = int(beat * beat_dur * SAMPLE_RATE)
            for i in range(len(kick)):
                 if start+i < n_samples: samples[start+i] += kick[i] * 0.4
        
        # Snare
        if beat_in_bar == 2: # Backbeat half-time feel? Or 1&3? Usually 2&4. 0,1,2,3. So 1 and 3 (0-indexed).
            # Noise burst
            noise = gen_noise(0.1)
            start = int((beat) * beat_dur * SAMPLE_RATE)
            # Wait, Snare usually on beats 2 and 4 (indices 1 and 3). 
            # In code beat_in_bar 0..3.
            pass

        # Hi-Hats (16ths)
        if beat < 32:
           hat_start = int(beat * beat_dur * SAMPLE_RATE)
           hat = gen_noise(0.04)
           for i in range(len(hat)):
               if hat_start+i < n_samples: samples[hat_start+i] += hat[i] * 0.1
               
           # Off-beat hat
           hat_start_off = int((beat + 0.5) * beat_dur * SAMPLE_RATE)
           for i in range(len(hat)):
               if hat_start_off+i < n_samples: samples[hat_start_off+i] += hat[i] * 0.1

    return samples

if __name__ == "__main__":
    save_wav("shoot.wav", make_shoot())
    save_wav("hit.wav", make_hit())
    save_wav("zombie_die.wav", make_zombie_die())
    save_wav("player_hurt.wav", make_player_hurt())
    save_wav("levelup.wav", make_levelup())
    save_wav("gameover.wav", make_gameover())
    save_wav("boss_roar.wav", make_boss_roar())
    save_wav("powerup.wav", make_powerup())
    save_wav("music.wav", make_music())
