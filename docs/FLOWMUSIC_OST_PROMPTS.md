# 《汐见风铃与盛夏微光》Flow Music 20 首完整真曲原声 OST 提示词与制片清单

> 本作品全部 **20 首真曲 BGM**（8 首核心主线场景曲 + 4 首女主专属角色曲 + 8 首扩展日常/情感/高潮/回忆曲）严格遵守 [`STYLE_BIBLE.json`](../STYLE_BIBLE.json) 音频规范（**全纯音乐 Instrumental**、**48000 Hz**、**-14 LUFS**、`TP <= -1.0 dBTP`、首静 ≤ 200ms、尾静 ≤ 300ms）。
> 可直接通过 `asset-pipeline` MCP 的 `generate_bgm_flowmusic` 工具无头（headless）调用本机 `flowmusic-auto-album-factory` 批量生成、自动 FFmpeg 两遍 `loudnorm` 母带化并过 `gate_audio(role="bgm")` 门禁：
>
> ```text
> generate_bgm_flowmusic(
>   prompts_file="pipeline/flowmusic_prompts.json",
>   headless=True,
>   output_dir="game/audio/bgm",
>   auto_gate=True
> )
> ```

---

## 一、核心 8 首主线与场景主题曲（01–08）

### 1. `bgm_title` — 主界面主题曲《汐见风铃与盛夏微光》
- **情绪与编曲**：清澈钢琴 + 玻璃风铃泛音 + 轻柔弦乐｜D 大调｜84 BPM｜目标 120s
```text
Instrumental only, no vocals. Luminous Japanese anime visual novel main title theme in Makoto Shinkai meets Yuzusoft healing style, D major, 84 BPM. Opens with sparkling Japanese glass wind chime harmonics and crystal-clear grand piano playing a memorable nostalgic main motif, blooming gracefully into warm soaring lyrical strings and gentle concert harp arpeggios. Sunlit seaside glass conservatory overlooking a sparkling blue summer ocean, pure heartfelt longing and bright hope, pristine studio concert mix, no harsh distortion, no vocals.
```

### 2. `bgm_summer_daily` — 晴海日常《碧海坡道与弹珠汽水》
- **情绪与编曲**：木吉他 + 轻快钢琴 + 铃鼓｜G 大调｜108 BPM｜目标 115s
```text
Instrumental only, no vocals. Bright refreshing Japanese visual novel summer slice-of-life BGM in Yuzusoft style, G major, 108 BPM. Crisp fingerstyle acoustic guitar strums, cheerful sparkling upright piano melody, light rhythmic tambourine and gentle shaker groove, warm pizzicato strings and soft acoustic bass. Breezy coastal hill road with a mint-white seaside tram and fizzy ramune soda under towering white summer clouds, joyful cozy everyday charm, uncluttered dialogue-friendly midrange, clean studio mix, no vocals.
```

### 3. `bgm_conservatory` — 花房主题《玻璃花房的日光折射》
- **情绪与编曲**：温暖八音盒 + 竖琴 + 舒缓钢琴｜F 大调｜78 BPM｜目标 120s
```text
Instrumental only, no vocals. Warm translucent Japanese anime visual novel sanctuary theme, F major, 78 BPM. Delicate antique music box and shimmering glass prism chime intro melting into gentle plucked concert harp arpeggios, intimate warm felt piano melody, and tender legato string pads. Golden summer sunlight refracting through hundreds of handmade glass wind chimes inside an old coastal botanical conservatory, serene, healing, pure dreamy warmth, uncluttered acoustic mix, no vocals.
```

### 4. `bgm_comedy` — 轻松搞笑《复兴委员会的吵闹午后》
- **情绪与编曲**：拨弦 + 俏皮木琴 + 轻快爵士鼓刷｜C 大调｜122 BPM｜目标 105s
```text
Instrumental only, no vocals. Playful witty Japanese visual novel comedy slice-of-life BGM in classic Yuzusoft style, C major, 122 BPM. Bouncy staccato pizzicato strings, cheeky bright marimba and xylophone lead melody, nimble jazzy acoustic piano runs, light swinging brushed snare drum and walking upright bass. Lively lighthearted banter among high school friends on a sunny summer afternoon, charming and energetic without harshness, crisp dialogue-friendly mix, no vocals.
```

### 5. `bgm_dusk_tender` — 黄昏心动《橘色电车与未寄出的信》
- **情绪与编曲**：抒情独奏钢琴 + 大提琴温润铺底｜降 E 大调｜72 BPM｜目标 125s
```text
Instrumental only, no vocals. Deeply tender romantic Japanese visual novel sunset ballad in Makoto Shinkai style, E-flat major, 72 BPM. Expressive lyrical solo grand piano carrying a bittersweet fluttering melody supported by warm singing solo cello, soft acoustic guitar harmonics, and lush velvet string swells. Tangerine and rose dusk sunlight streaming through a seaside tram window, unspoken first love feelings and quiet heartbeat warmth, intimate acoustic hall mix, no vocals.
```

### 6. `bgm_rain_hope` — 骤雨与温柔《雨声、檐下与彩虹》
- **情绪与编曲**：透明电钢琴 + 柔和弦乐｜A 大调｜76 BPM｜目标 120s
```text
Instrumental only, no vocals. Poetic translucent Japanese anime visual novel summer rain shower theme, A major, 76 BPM. Crystalline Rhodes electric piano and soft felt piano droplets evoking gentle summer rain on glass, gradually embraced by warm comforting string ensemble, delicate flute countermelody, and subtle shimmering chime overtones. Sheltering together under a wooden seaside station roof as clouds part to reveal a rainbow over wet rails, gentle reassurance and quiet hope, pristine studio mix, no vocals.
```

### 7. `bgm_festival` — 夏祭烟火《汐见花火夜》
- **情绪与编曲**：清雅和风笛韵 + 现代治愈钢琴｜D 大调｜96 BPM｜目标 120s
```text
Instrumental only, no vocals. Radiant nostalgic Japanese summer festival anime visual novel soundtrack, D major with warm Japanese pentatonic accents, 96 BPM. Graceful expressive shinobue bamboo flute melody intertwined with sparkling modern healing grand piano, delicate koto plucks, warm sweeping strings, and gentle subtle festive percussion pulse. Glowing orange paper lanterns along a coastal seawall and blossoming fireworks reflecting on calm summer sea, romantic, festive yet deeply touching and refined, clean studio mix, no vocals.
```

### 8. `bgm_miracle_epilogue` — 终章与奇迹《盛夏微光的约定》
- **情绪与编曲**：宏大温暖剧场版钢琴弦乐合奏｜D 大调｜90 BPM｜目标 135s
```text
Instrumental only, no vocals. Transcendent heartwarming Makoto Shinkai theatrical anime visual novel true ending finale theme, D major, 90 BPM. Opens with delicate Japanese glass wind chimes and bright soaring grand piano recalling the main melody, swelling majestically into lush sweeping orchestral strings, shimmering concert harp glissandos, warm acoustic guitar, glowing french horns, and uplifting soft orchestral percussion. Reborn glass conservatory bathed in dazzling summer starlight and golden morning sunbeams, joyful tears and pure eternal promise, cinematic studio perfection, no vocals.
```

---

## 二、4 位女主专属角色主题曲（09–12）

### 9. `bgm_hina_theme` — 日向阳菜角色主题曲《向日葵与柠檬气泡》
- **情绪与编曲**：轻快元气夏日吉他 + 明亮钢琴 + 跳跃铃鼓｜A 大调｜118 BPM｜目标 110s
```text
Instrumental only, no vocals. Bright energetic Japanese visual novel heroine character theme in Yuzusoft style, A major, 118 BPM. Sparkly sunny acoustic guitar strumming, joyful bouncing upright piano melody, crisp playful tambourine and light snare groove, warm upbeat bass and cheerful glockenspiel accents. Sunflowers, fizzy lemon soda, and a lively affectionate childhood friend smiling on a dazzling blue summer afternoon, uplifting and refreshing, clean studio mix, no vocals.
```

### 10. `bgm_shiori_theme` — 白露栞角色主题曲《潮汐琉璃与透明回响》
- **情绪与编曲**：空灵通透钢片琴 + 清澈独奏钢琴 + 柔和弦乐泛音｜E 大调｜76 BPM｜目标 120s
```text
Instrumental only, no vocals. Ethereal translucent Japanese visual novel heroine theme in Makoto Shinkai style, E major, 76 BPM. Sparkling crystal celesta and glass wind chime harmonics opening into a pure delicate solo grand piano melody, accompanied by soft airy string harmonics and gentle harp arpeggios. Cool sea breeze, translucent azure glass chimes refracting sunlight, serene quiet grace hiding tender warmth, pristine concert hall reverb, no eerie drones, no vocals.
```

### 11. `bgm_honoka_theme` — 浅羽穗花角色主题曲《白桃押花与初恋微风》
- **情绪与编曲**：柔和粉彩音乐盒 + 温暖长笛/竖琴 + 细腻钢琴｜F 大调｜88 BPM｜目标 115s
```text
Instrumental only, no vocals. Pure sweet first-love Japanese visual novel heroine theme in Yuzusoft style, F major, 88 BPM. Delicate pastel music box intro blossoming into warm lyrical flute melody, tender plucked concert harp, gentle intimate acoustic piano chords, and soft comforting strings. Pressed white peach blossoms, handmade glass bookmark, sincere gentle smile and translucent summer breeze, heartwarming innocent sweetness, clean studio mix, no vocals.
```

### 12. `bgm_rion_theme` — 星野凛音角色主题曲《星海竖笛与傲娇节拍》
- **情绪与编曲**：灵动俏皮木管/竖笛主奏 + 轻快拨弦 + 甜美钢琴转折｜D 大调｜112 BPM｜目标 110s
```text
Instrumental only, no vocals. Playful charming Japanese visual novel tsundere heroine theme in Yuzusoft style, D major, 112 BPM. Nimble expressive wooden recorder and flute lead dancing over crisp staccato pizzicato strings and bouncy acoustic piano rhythm, softening gracefully in the bridge into a sweet romantic piano and warm cello phrase showing her hidden affectionate side. Bright seaside school corridor, witty, spirited and endearing, crisp dialogue-friendly mix, no vocals.
```

---

## 三、扩展场景、告白与情感高潮曲（13–20）

### 13. `bgm_morning_tram` — 晨间通学《薄荷电车与海风清晨》
- **情绪与编曲**：清新晨光木吉他 + 柔和节拍 + 微风铃声｜G 大调｜102 BPM｜目标 115s
```text
Instrumental only, no vocals. Fresh luminous Makoto Shinkai morning commute anime visual novel BGM, G major, 102 BPM. Crisp acoustic guitar fingerpicking, sparkling sunlit piano chords, gentle brushed light percussion, subtle rhythmic shaker evoking a mint-white coastal tram gliding beside a glittering morning sea, accented with delicate glass chime sparkles. Hopeful crisp morning sunlight, airy and inviting, clean studio mix, no vocals.
```

### 14. `bgm_classroom_noon` — 午后教室《白纱窗帘与懒洋洋的蝉鸣》
- **情绪与编曲**：舒缓慵懒校园钢琴 + 柔和马林巴 + 清脆击弦｜C 大调｜82 BPM｜目标 115s
```text
Instrumental only, no vocals. Relaxed cozy Japanese visual novel summer afternoon classroom BGM, C major, 82 BPM. Gentle laid-back felt piano playing a lazy nostalgic melody, warm mellow marimba harmonics, soft plucked acoustic guitar and delicate pizzicato touches. White gauze curtains billowing slowly in warm ocean breeze outside a sunlit seaside high school classroom, peaceful drowsy summer warmth, uncluttered behind dialogue, no vocals.
```

### 15. `bgm_shopping_fun` — 潮风商店街《刨冰、弹珠汽水与吵闹午后》
- **情绪与编曲**：欢快复古夏日商店轻爵士 + 尤克里里 + 俏皮木琴｜降 B 大调｜120 BPM｜目标 105s
```text
Instrumental only, no vocals. Cheerful retro Japanese seaside shopping street visual novel BGM, B-flat major, 120 BPM. Upbeat breezy summer light jazz featuring sunny ukulele strums, cheeky playful xylophone and marimba melody, swinging acoustic piano comping, light brushed drums and nimble walking acoustic bass. Shaved ice stalls, clinking glass ramune bottles, striped awnings and lively friendly laughter on a bright summer afternoon, crisp warm mix, no vocals.
```

### 16. `bgm_flower_terrace` — 阶梯海滨花圃《海风与野花漫坡》
- **情绪与编曲**：轻盈田园圆舞曲钢琴 + 温暖弦乐 + 微风长笛｜G 大调 3/4 拍｜92 BPM｜目标 115s
```text
Instrumental only, no vocals. Graceful pastoral Japanese visual novel waltz in 3/4 time, G major, 92 BPM. Light dancing acoustic piano waltz accompaniment, breezy singing concert flute melody, warm lush string ensemble swells, and gentle acoustic guitar arpeggios. Terraced coastal flower garden filled with pink and white wild blossoms overlooking a sparkling azure bay, airy, radiant, romantic and refreshing, clean studio mix, no vocals.
```

### 17. `bgm_sunset_confession` — 夕阳告白《橘色海平面上的心跳》
- **情绪与编曲**：极度深情新海诚剧场版告白钢琴 + 渐强温暖大提琴与弦乐｜降 E 大调｜70 BPM｜目标 130s
```text
Instrumental only, no vocals. Deeply moving Makoto Shinkai theatrical anime visual novel confession soundtrack, E-flat major, 70 BPM. Begins with an intimate tender solo grand piano carrying a heartfelt yearning melody, gradually joined by an expressive singing solo cello and swelling lush romantic orchestral strings building to an emotional luminous golden climax. Glowing tangerine sunset over the summer ocean horizon, racing heartbeat and sincere eternal love, pristine cinematic studio master, no vocals.
```

### 18. `bgm_starry_promise` — 星空约定《白灯塔与夏夜星河》
- **情绪与编曲**：静谧浪漫夜空钢琴 + 竖琴琶音 + 水晶泛音｜降 D 大调｜72 BPM｜目标 125s
```text
Instrumental only, no vocals. Serene romantic starry summer night anime visual novel ballad, D-flat major, 72 BPM. Intimate luminous grand piano nocturne intertwined with shimmering concert harp arpeggios, crystalline glass chime harmonics, and whisper-soft velvet string pads. Standing beside a white coastal lighthouse beneath a breathtaking Milky Way summer sky, quiet eternal vow, pure magic and tender tranquility, clean concert reverb, no vocals.
```

### 19. `bgm_storm_resolve` — 暴雨守护《骤雨穹顶与紧握的手》
- **情绪与编曲**：略带紧迫感且充满希望的节奏弦乐 + 坚定钢琴｜A 小调转 C 大调｜124 BPM｜目标 115s
```text
Instrumental only, no vocals. Emotional determined Japanese anime visual novel dramatic theme in Makoto Shinkai style, A minor rising toward hopeful C major, 124 BPM. Driving rhythmic grand piano ostinato, urgent passionate legato and staccato orchestral strings, steady uplifting timpani and warm orchestral percussion, soaring hopeful violin melody breaking through the rain. Holding hands tightly inside a glass conservatory during a sudden summer squall with unwavering courage and devotion, zero horror or scary dissonance, clean cinematic mix, no vocals.
```

### 20. `bgm_warm_memory` — 温柔回忆《三十年前的汐砂风铃》
- **情绪与编曲**：怀旧温润手风琴 + 温暖木吉他 + 轻柔八音盒｜F 大调｜78 BPM｜目标 120s
```text
Instrumental only, no vocals. Nostalgic bittersweet healing Japanese visual novel reminiscence theme, F major, 78 BPM. Warm expressive European-style accordion melody gently paired with fingerstyle nylon acoustic guitar, delicate antique music box sparkles, and soft tender upright piano chords. Treasured sepia memories of handmade seaside glass wind chimes from thirty summers ago, comforting gentle ache and loving warmth, clean intimate studio mix, no vocals.
```
