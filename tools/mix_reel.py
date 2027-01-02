"""Apply the Sunday Price V2.3 speech-relative piano level to a new reel."""
import argparse
import json
from pathlib import Path
import subprocess
import numpy as np
from scipy.ndimage import gaussian_filter1d, maximum_filter1d
from scipy.io.wavfile import write

RATE = 48000
CONFIG = Path(__file__).resolve().parents[1] / 'config/reel.config.json'


def read(path):
    cmd = ['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', str(RATE),
           '-f', 'f32le', '-']
    return np.frombuffer(subprocess.check_output(cmd), '<f4').astype(float)


def rms(x):
    return np.sqrt(np.mean(x*x))


def levels(x):
    return np.sqrt(np.mean(x.reshape(-1, 480)**2, axis=1))


def mix(speech, music, length, settings):
    if len(speech) > length or len(music) < length:
        raise ValueError('Provide the complete voice within the duration and a piano track covering it.')
    if rms(speech) < 1e-7:
        raise ValueError('No voice signal.')
    speech = np.pad(speech * (.08 / rms(speech)), (0, length-len(speech)))
    music = music[:length].copy()
    times = np.arange(length)/RATE
    v = levels(speech)
    active = v > .013
    if not active.any():
        raise ValueError('No active speech.')
    duck = gaussian_filter1d(maximum_filter1d(active.astype(float), 17, origin=-3), 6)
    env = np.sqrt(gaussian_filter1d(levels(music)**2, 134))
    ticks = np.arange(len(v)) * .01
    music *= np.interp(times, ticks, np.clip(np.median(env)/np.maximum(env, 1e-6), .48, 2.5)**.82)
    music *= 10**(-settings['duck_db']*np.interp(times, ticks, duck)/20)
    music *= np.clip(np.minimum(times/.12, (times[-1]-times)/1.5), 0, 1)
    played = rms(levels(music)[active])
    if played < 1e-7:
        raise ValueError('No piano under speech.')
    music *= rms(v[active])*10**(settings['relative_db']/20)/played
    measured = 20*np.log10(rms(levels(music)[active])/rms(v[active]))
    print(f'Piano during speech {measured:.2f} dB relative to voice')
    return speech, music


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('speech', 'music', 'output'):
        parser.add_argument(key, type=Path)
    parser.add_argument('--seconds', type=float, required=True)
    parser.add_argument('--fx', type=Path)
    args = parser.parse_args()
    length = round(args.seconds*100)*480
    if args.output.exists() or args.output.suffix.lower() != '.wav':
        parser.error('Choose a new .wav output path.')
    settings = json.loads(CONFIG.read_text(encoding='utf8'))['audio']['piano']
    voice, bed = mix(read(args.speech), read(args.music), length, settings)
    result = voice + bed
    if args.fx:
        fx = read(args.fx)
        result[:min(length,len(fx))] += fx[:length]
    result *= min(1., .95/max(np.max(np.abs(result)), 1e-9))
    write(args.output, RATE, result.astype('float32'))


if __name__ == '__main__':
    main()
