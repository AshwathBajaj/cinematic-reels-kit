"""Plan narration paragraphs without generating speech or printing private IDs."""
import json, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
cfg = json.loads((root/'config/narrator.json').read_text('utf-8-sig'))
binding = root/'config/narrator.local.json'
if not binding.exists() or not json.loads(binding.read_text('utf-8-sig')).get('voice_id'):
    sys.exit('Reconnect the saved narrator using docs/narrator.md before recording.')
if len(sys.argv) != 2:
    sys.exit('Usage: python tools/prepare_narration.py script.txt')
script = Path(sys.argv[1]).read_text('utf-8-sig').strip()
if not script:
    sys.exit('Empty narration script.')
paragraphs = [' '.join(p.split()) for p in script.split('\n\n') if p.strip()]
print(cfg['name'], '— local binding found. Confirm with Sound get_voice.')
for i, p in enumerate(paragraphs, 1):
    n = len(p.split())
    print(f"Section {i}: {n} words, approximately {60*n/cfg['words_per_minute']:.1f} seconds")
