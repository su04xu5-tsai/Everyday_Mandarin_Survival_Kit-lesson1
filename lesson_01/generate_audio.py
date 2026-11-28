"""Generate Mandarin neural TTS audio for Lesson 1 (认识你很高兴，你是哪国人？) with edge-tts.
Usage:  pip install edge-tts   then   python generate_audio.py
"""
import asyncio
from pathlib import Path
import edge_tts

BASE_DIR = Path(__file__).resolve().parent
AUDIO_DIR = BASE_DIR / "audio"
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

VOICES = {
    "npc": "zh-CN-YunyangNeural",
    "david": "zh-CN-YunxiNeural",
    "xiaomei": "zh-CN-XiaoxiaoNeural",
    "narrator": "zh-CN-XiaoyiNeural",
}

# MPEG-2 Layer 3, 24kHz, 48kbps, Mono silent frame (144 bytes = 24 ms)
SILENT_FRAME = b"\xff\xf3\x64\xc4" + b"\x00" * 140
PAUSE_MEDIUM = SILENT_FRAME * 24
PAUSE_LONG = SILENT_FRAME * 36

TRACKS = [
    ("warmup_01.mp3", "narrator", "你好！你叫什么名字？", "-10%"),
    ("warmup_02.mp3", "narrator", "你是哪国人？", "-10%"),
    ("warmup_03.mp3", "narrator", "你是学生吗？", "-10%"),
    ("d1_01.mp3", "npc", "你好！我姓王，我是老师。你叫什么名字？", "-5%"),
    ("d1_02.mp3", "david", "王老师，您好！我叫大卫。", "-5%"),
    ("d1_03.mp3", "npc", "大卫，你是哪国人？", "-5%"),
    ("d1_04.mp3", "david", "我是美国人。", "-5%"),
    ("d1_05.mp3", "xiaomei", "你好，大卫！我叫小美。认识你很高兴！", "-5%"),
    ("d1_06.mp3", "david", "认识你我也很高兴！你是中国人吗？", "-5%"),
    ("d1_07.mp3", "xiaomei", "是，我是中国人。你是学生吗？", "-5%"),
    ("d1_08.mp3", "david", "对，我是学生。你呢？", "-5%"),
    ("d1_09.mp3", "xiaomei", "我是医生。", "-5%"),
    ("d2_01.mp3", "xiaomei", "大卫，你姓什么？", "-5%"),
    ("d2_02.mp3", "david", "我姓布朗，叫大卫。你呢？", "-5%"),
    ("d2_03.mp3", "xiaomei", "我姓李，叫李小美。这是我的名片。", "-5%"),
    ("d2_04.mp3", "david", "你是老师吗？", "-5%"),
    ("d2_05.mp3", "xiaomei", "不是，我是医生。你呢？", "-5%"),
    ("d2_06.mp3", "david", "我不是老师，我是学生。", "-5%"),
    ("vocab_01.mp3", "narrator", "你好", "-10%"),
    ("vocab_02.mp3", "narrator", "您", "-10%"),
    ("vocab_03.mp3", "narrator", "叫", "-10%"),
    ("vocab_04.mp3", "narrator", "名字", "-10%"),
    ("vocab_05.mp3", "narrator", "姓", "-10%"),
    ("vocab_06.mp3", "narrator", "什么", "-10%"),
    ("vocab_07.mp3", "narrator", "是", "-10%"),
    ("vocab_08.mp3", "narrator", "哪", "-10%"),
    ("vocab_09.mp3", "narrator", "国", "-10%"),
    ("vocab_10.mp3", "narrator", "人", "-10%"),
    ("vocab_11.mp3", "narrator", "认识", "-10%"),
    ("vocab_12.mp3", "narrator", "高兴", "-10%"),
    ("vocab_13.mp3", "narrator", "你呢", "-10%"),
    ("vocab_14.mp3", "narrator", "也", "-10%"),
    ("vocab_15.mp3", "narrator", "不", "-10%"),
    ("vocab_16.mp3", "narrator", "吗", "-10%"),
    ("vocab_17.mp3", "narrator", "学生", "-10%"),
    ("vocab_18.mp3", "narrator", "老师", "-10%"),
    ("vocab_19.mp3", "narrator", "医生", "-10%"),
    ("vocab_20.mp3", "narrator", "中国", "-10%"),
    ("vocab_21.mp3", "narrator", "美国", "-10%"),
    ("vocab_22.mp3", "narrator", "名片", "-10%"),
    ("bonus_01.mp3", "xiaomei", "英国", "-10%"),
    ("bonus_02.mp3", "xiaomei", "日本", "-10%"),
    ("bonus_03.mp3", "xiaomei", "法国", "-10%"),
    ("bonus_04.mp3", "xiaomei", "澳大利亚", "-10%"),
    ("bonus_05.mp3", "xiaomei", "朋友", "-10%"),
    ("bonus_06.mp3", "xiaomei", "工程师", "-10%"),
    ("bonus_07.mp3", "xiaomei", "先生", "-10%"),
    ("bonus_08.mp3", "xiaomei", "再见", "-10%"),
    ("grammar_01.mp3", "xiaomei", "我姓王，我叫王明。", "-10%"),
    ("grammar_02.mp3", "xiaomei", "我是美国人。", "-10%"),
    ("grammar_03.mp3", "xiaomei", "他是老师。", "-10%"),
    ("grammar_04.mp3", "xiaomei", "你是哪国人？", "-10%"),
    ("grammar_05.mp3", "xiaomei", "你叫什么名字？", "-10%"),
    ("grammar_06.mp3", "xiaomei", "你姓什么？", "-10%"),
    ("grammar_07.mp3", "xiaomei", "我是学生，你呢？", "-10%"),
    ("grammar_08.mp3", "xiaomei", "我叫大卫，你呢？", "-10%"),
    ("grammar_09.mp3", "xiaomei", "我很好，你呢？", "-10%"),
    ("grammar_10.mp3", "xiaomei", "你是中国人吗？", "-10%"),
    ("grammar_11.mp3", "xiaomei", "我也是学生。", "-10%"),
    ("grammar_12.mp3", "xiaomei", "我不是老师。", "-10%"),
]


async def synth_one(sem, filename, role, text, rate):
    async with sem:
        for attempt in range(3):
            try:
                await edge_tts.Communicate(text=text, voice=VOICES[role], rate=rate).save(str(AUDIO_DIR / filename))
                return
            except Exception as exc:  # network hiccup -> retry
                if attempt == 2:
                    raise
                await asyncio.sleep(1.5)


def strip_id3(data: bytes) -> bytes:
    if data[:3] == b"ID3" and len(data) > 10:
        size = ((data[6] & 0x7F) << 21) | ((data[7] & 0x7F) << 14) | ((data[8] & 0x7F) << 7) | (data[9] & 0x7F)
        return data[10 + size:]
    return data


def concat_mp3(files, output_name, pause):
    parts = []
    for idx, fname in enumerate(files):
        parts.append(strip_id3((AUDIO_DIR / fname).read_bytes()))
        if idx < len(files) - 1:
            parts.append(pause)
    (AUDIO_DIR / output_name).write_bytes(b"".join(parts))


async def main():
    sem = asyncio.Semaphore(5)
    await asyncio.gather(*(synth_one(sem, f, r, t, rate) for f, r, t, rate in TRACKS))
    concat_mp3([f"d1_{i:02d}.mp3" for i in range(1, 10)], "dialogue_1_full.mp3", PAUSE_MEDIUM)
    concat_mp3([f"d2_{i:02d}.mp3" for i in range(1, 7)], "dialogue_2_full.mp3", PAUSE_MEDIUM)
    concat_mp3([f"vocab_{i:02d}.mp3" for i in range(1, 23)], "vocab_all.mp3", PAUSE_LONG)
    print(f"Generated {len(TRACKS)} clips + 3 combined tracks in {AUDIO_DIR}")


if __name__ == "__main__":
    asyncio.run(main())
