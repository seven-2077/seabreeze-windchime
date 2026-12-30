## ============================================================================
## 《汐见风铃与盛夏微光》 — 主线第二幕：盛夏羁绊与古铃修复篇（第 4–7 章）
## 严格遵守 ENGINE_CONTRACT.md：双语 ja||zh、防超框字数红线、统一资产路径
## ============================================================================

label common_ch04:
    $ current_chapter = "第4章 · 潮风商店街与刨冰大作战"
    $ reader_anchor("common_ch04")
    $ set_scene_meta("07.25", "汐见町 · 潮风商店街", "晴")

    scene bg shopping_street_day with sunlight_fade
    play sound "audio/sfx/sfx_cicada_summer.ogg"
    play music "audio/bgm/bgm_shopping_fun.ogg" fadein 1.0
    show shinkai_bokeh_field

    "夏休みに入って五日目。潮風商店街は真夏の活気で溢れていた。||放暑假第五天，潮风商店街满是蝉鸣与盛夏烟火气。"
    "懐かしい縞模様の日除けの下、氷の旗が潮風にぱたぱた揺れている。||复古条纹遮阳篷下，写着“冰”字的小旗在海风里哗啦作响。"

    show hina happy at pos_center, sprite_hop with dissolve
    voice "audio/voice/hina/c04_hina_01.ogg"
    hina "わーい、商店街だー！晴真、宣伝写真と特製かき氷、両方いこうね！||好耶，到商店街啦！晴真，宣传照和特制刨冰咱们全都要！"

    haruma "おい陽菜、本来の目的を忘れるなよ。一つ目の古風鈴探しだぞ。||喂阳菜，别忘了正经任务啊，咱们是来找第一枚古风铃的。"

    kotoha "老舗かき氷屋のおばあちゃんに聞いたら、屋根裏にあるかもって！||我问过老刨冰店奶奶啦，她说阁楼箱子里可能收着呢！"

    play music "audio/bgm/bgm_comedy.ogg" fadein 0.8
    takumi "よし！探し出す前の腹ごしらえに、名物メガ盛りかき氷に挑戦だ！||好！寻宝前先填饱肚子，挑战镇店招牌巨无霸刨冰山！"

    "山のように盛られたブルーハワイを前に、拓海は誇らしげにスプーンを構えた。||面对堆得像雪山一样的蓝色夏威夷刨冰，拓海豪迈地举起了勺子。"

    takumi "うおおっ、一気に食うぜ――ぐわぁぁっ！頭がキーンってするぅ！！||呜哦，一口气炫完——咕哇啊！脑仁被冻到发麻啦！！"

    show hina happy at pos_left, sprite_hop with dissolve
    hina "あははは！拓海、毎年おんなじ顔してるじゃん！写真撮ろーっと！||啊哈哈哈！拓海，你每年都是同款表情诶！快拍下来！"

    show rion neutral at pos_right with dissolve
    rion "まったく、子供みたいにはしゃいで……甘いものばかり呆れるわね。||真是的，一个个像小孩子似的闹腾……光吃甜食太不像话了。"

    "そう言いながら、凛音の手元には特大の宇治抹茶パフェが置いてあった。||嘴上这么嫌弃着，凛音手边却摆着一杯满满当当的宇治抹茶芭菲。"

    haruma "……なあ星野。さっきからスプーンの進み、めちゃくちゃ早くないか？||……我说星野，你刚才起挖勺子的速度，未免也太快了吧？"

    show rion blush at pos_right, sprite_shock with dissolve
    voice "audio/voice/rion/c04_rion_01.ogg"
    rion "うっ……ま、抹茶はほろ苦いから甘味にカウントされないの！見ないで！||唔……抹、抹茶带点微苦所以不算甜品！不准盯着我看！"

    show honoka smile at pos_center with dissolve
    honoka "ふふっ、凛音先輩、抹茶パフェとっても美味しそうに食べてますね♪||呵呵，凛音前辈吃抹茶芭菲的样子，看起来好幸福呀♪"

    show rion blush at pos_right, sprite_shy with dissolve
    rion "浅羽さんまで……！ほら、食べ終わったら手分けして買い出しに行くわよ！||连浅羽同学也……！好啦，吃完赶紧分组去买展品耗材！"

    hide hina with dissolve
    hide honoka with dissolve
    hide rion with dissolve

    "老舗の屋根裏をみんなで大捜索した末、埃まみれの木箱が開いた。||全员钻进老店阁楼翻箱倒柜一番后，终于打开了一只蒙尘的旧木箱。"
    "中から現れたのは、淡い橙色の氷裂が走る『柑橘ラムネの鈴』だ。||映入眼帘的，是一枚泛着淡橘微光、布满细密冰裂纹的“柑橘汽水之铃”。"
    "店主のおばあちゃん曰く、昔海へ出た兄と交わした約束の鈴らしい。||据老刨冰店奶奶说，那是几十年前出海的哥哥临别前留给她的约定之铃。"
    "買い出しの時間、商店街と海辺の自販機を誰とペアで回ろうか？||趁着下午采买耗材的工夫，要和谁结伴逛商店街呢？"

    menu:
        "陽菜と宣伝用の海辺写真を撮る||陪阳菜拍商店街宣传胶片":
            $ add_affection("hina", 1, "风铃轻响 · 日向阳菜 +1", "迎着海风奔跑的她，笑颜比盛夏更耀眼。")
            show hina happy at pos_center, sprite_hop with dissolve
            hina "やった！モデルはお任せあれ！晴真、一番可愛く撮ってよねっ！||太好啦！模特包在我身上！晴真，要把我拍得最可爱哦！"
            play sound "audio/sfx/sfx_camera_shutter.ogg"
            "商店街の路地裏から海へ抜ける瞬間、陽菜がくるりと振り返る。||从商店街小巷奔向碧海的那一刻，阳菜迎风俏皮地回过头。"
            show hina blush at pos_center, sprite_shy with dissolve
            hina "……ねえ、その写真、あとで私にも一枚焼き増ししてくれる？||……呐，刚才那张照片，回头能也帮我多洗一张留念吗？"
            haruma "もちろんだ。とびきりの一枚に仕上げてやるよ。||当然没问题，一定给你冲印得漂漂亮亮的。"
            hide hina with dissolve

        "栞と古いガラス細工の店を覗く||陪栞逛巷子里的复古玻璃店":
            $ add_affection("shiori", 1, "风铃轻响 · 白露栞 +1", "玻璃珠折射的阳光温柔落在她纤长睫毛上。")
            show shiori smile at pos_center with dissolve
            shiori "……こういうお店、ずっと来てみたかったんです。一人だと勇気が出なくて。||……这种热闹的小店，我一直想逛逛，只是以前不敢一个人来。"
            "小さな琉璃玉を光に透かす栞の横顔は、ガラス以上に澄んでいた。||将水蓝玻璃珠举向阳光的栞，侧脸比琉璃本身还要澄澈。"
            show shiori blush at pos_center, sprite_shy with dissolve
            shiori "夏川くんと一緒なら、人混みもあまり怖くありませんね。||只要和夏川同学走在一起，热闹的人群好像也没那么可怕呢。"
            haruma "なら、今度も俺が人除けになってやるから、いつでも誘ってくれ。||那以后我也当你的开路保镖，随时叫我陪你来。"
            hide shiori with dissolve

        "穂花と包装用のリボンを選ぶ||陪穗花挑选押花包装丝带":
            $ add_affection("honoka", 1, "风铃轻响 · 浅羽穗花 +1", "白桃色丝带轻拂指尖，带着清甜梨涡笑意。")
            show honoka smile at pos_center, sprite_hop with dissolve
            honoka "先輩、この桃色のリボンと空色の紐、どちらが可愛いでしょうか？||前辈，这条浅桃色丝带和天蓝色细绳，哪一个更可爱呀？"
            "迷う穂花の髪にそっと桃色のリボンが映えて、思わず見惚れてしまう。||纠结着的穗花发梢映着淡桃色丝带，看得我一时微微走神。"
            show honoka blush at pos_center, sprite_shy with dissolve
            honoka "あ、あの……先輩？私のお顔に、何かついてますか……？||那、那个……前辈？我脸上是不是沾到什么东西了……？"
            haruma "いや、桃色がすごく似合うなって思って。それにしよう。||没，只是觉得浅桃色特别衬你。就选这条吧。"
            hide honoka with dissolve

        "凛音と工具店の備品リストを回る||陪凛音按清单采购工具耗材":
            $ add_affection("rion", 1, "风铃轻响 · 星野凛音 +1", "买完冰汽水时，两人的指尖轻轻碰在了一起。")
            show rion neutral at pos_center with dissolve
            rion "ふふん、リスト通りなら三十分で終わるわ。ついてきなさい夏川！||哼哼，照我的清单来半小时就能搞定。跟紧我哦，夏川！"
            "テキパキと交渉する凛音に感心しつつ、帰りに冷たい麦茶を手渡した。||一边佩服着利落砍价的凛音，回程时我顺手递给她一罐冰麦茶。"
            show rion blush at pos_center, sprite_shy with dissolve
            rion "わっ、冷たっ……あ、ありがと。……あんたも意外と気が利くのね。||哇，好冰……谢、谢谢。……你这家伙，偶尔还挺贴心的嘛。"
            haruma "いつもお世話になってる会計様への差し入れだ。||给辛苦管账的会计大人的慰劳品嘛。"
            hide rion with dissolve

    $ set_scene_meta("07.25", "汐见町 · 碧海坡道", "黄昏")
    scene bg slope_dusk with ocean_dissolve
    play music "audio/bgm/bgm_dusk_tender.ogg" fadein 1.2

    "夕方。俺が『柑橘ラムネの鈴』の氷裂を丁寧に直して店先に吊るした。||傍晚，我修补好“柑橘汽水之铃”的冰裂纹，亲手挂回了老店屋檐下。"
    "金継ぎ風の細い線が夕陽を弾き、まるで夏の記憶を優しく縫い合わせたみたいだ。||细细的金缮修补纹折射着晚霞，仿佛把往昔夏日记忆温柔缝合在了一起。"

    play sound "audio/sfx/sfx_windchime_magic.ogg"
    "――チリン、と柑橘の香りを運ぶような爽やかな音色が響き渡る。||——叮铃，宛如裹挟着橘子汽水甜香的清脆铃音瞬间荡开。"
    "淡い金色の光の中で、昔海へ出た兄からの懐かしい約束が店主の耳に届いた。||暖金色微光里，昔日出海远行的兄长留下的温柔问候，轻轻传入老店主耳中。"
    "『元気でやっているか。また汐見の夏に、冷たいかき氷を一緒に食べよう』――||“过得还好吗？等下个汐见之夏，咱们再一起吃冰镇刨冰吧”——"

    sosuke "見事な腕前だ、晴真。これで一つ目の古風鈴が息を吹き返したね。||好手艺啊晴真。这样一来，第一枚古风铃就重获新生了。"

    "涙を拭いて笑うおばあちゃんの姿に、俺たちの胸も温かく満たされた。||看着拭去泪花满脸笑意的老奶奶，我们所有人心底都暖洋洋的。"

    jump common_ch05


## ============================================================================
## 第 5 章：阶梯海滨花圃的夏日特训
## ============================================================================

label common_ch05:
    $ current_chapter = "第5章 · 阶梯海滨花圃的夏日特训"
    $ reader_anchor("common_ch05")
    $ set_scene_meta("07.29", "海角山丘 · 阶梯海滨花圃", "晴")

    scene bg flower_terrace_day with sunlight_fade
    play sound "audio/sfx/sfx_footsteps_wood.ogg"
    play music "audio/bgm/bgm_flower_terrace.ogg" fadein 1.0
    show summer_petals_drift

    "七月も残りわずか。今日は花房の隣にある海辺花壇を手入れする日だ。||七月已近尾声，今天全员集结在玻璃花房旁的阶梯海滨花圃。"
    "白と淡桃の野花が潮風に揺れるこの場所は、穂花のとっておきのホーム。||粉白野花随海风摇曳的木阶花圃，正是浅羽穗花最闪耀的主场。"

    show honoka happy at pos_center, sprite_hop with dissolve
    voice "audio/voice/honoka/c05_honoka_01.ogg"
    honoka "今日は私が先生です！みんなで押し花しおりと苺スイーツを作りましょう！||今天换我来当小老师！大家一起做押花书签和草莓甜点吧！"

    "純白のワンピースが朝の光に透けて、穂花のえくぼが眩しく微笑む。||纯白连衣裙在海滨晨光下轻透柔软，穗花笑得颊边梨涡甜极了。"

    show shiori smile at pos_left with dissolve
    voice "audio/voice/shiori/c05_shiori_01.ogg"
    shiori "……お花をガラスに閉じ込めるなんて、風鈴と少し似ていますね。||……把夏花封进透明书签里，感觉和玻璃风铃有点像呢。"

    show honoka smile at pos_center with dissolve
    honoka "はい！夏の綺麗な瞬間を、ずっと手元に残しておけるんです。||嗯！这样就能把夏天最美好的瞬间，一直留在手边啦。"

    hide shiori with dissolve
    hide honoka with dissolve

    $ set_scene_meta("07.29", "潮风商店街 · 白帆咖啡屋", "晴")
    scene bg cafe_day with ocean_dissolve
    play sound "audio/sfx/sfx_door_chime.ogg"
    "休憩時間は白帆カフェの厨房を借りて、特製スイーツの試食会を開くことに！||休息时间，大家借用了白帆咖啡屋的清爽角落举办限定甜点试吃会！"
    "穂花特製の冷たい白桃苺パンナコッタが、みんなのテーブルに運ばれた。||穗花亲手冰好的白桃草莓奶冻，散发着清甜香气端上了桌。"

    show rion neutral at pos_right with dissolve
    rion "ふーん、一応試食してあげるわ。……んっ！？これ、すごく……！||哼，那我就姑且试吃一口吧。……唔！？这个也太……！"

    "驚いた顔をした次の瞬間、凛音のスプーンが猛スピードで動き出した。||露出一瞬惊艳神色后，凛音手里的甜品勺立刻进入了高速模式。"

    show rion blush at pos_right, sprite_shy with dissolve
    voice "audio/voice/rion/c05_rion_01.ogg"
    rion "と、糖度規定オーバーよ！……でも、二口目も確認しないと評価できないし！||甜、甜度超标啦！……不过不吃第二口就没法客观评价嘛！"

    "そう言いながら、凛音はあっという間にカップを空にしてしまった。||嘴上这么说着，凛音三下五除二就把整杯草莓奶冻吃得干干净净。"

    takumi "星野さん、それ全部食べた人のセリフじゃないだろ！||星野同学，你这完全不是光盘人士该说的台词吧！"

    hide rion with dissolve

    $ set_scene_meta("07.29", "海角山丘 · 阶梯海滨花圃", "晴")
    scene bg flower_terrace_day with petal_dissolve
    play music "audio/bgm/bgm_honoka_theme.ogg" fadein 1.0
    show honoka blush at pos_center, sprite_shy with dissolve
    voice "audio/voice/honoka/c05_honoka_02.ogg"
    honoka "あの、先輩……これ、さっき一番綺麗にできた押し花しおりです。||那个，前辈……这枚是刚才做得最漂亮的透明押花玻璃书签。"
    honoka "よかったら、お守り代わりに受け取ってもらえませんか？||如果不嫌弃的话，能请前辈收下当作夏日护身符吗？"

    "小さな桜と海色のカスミソウが封じられた透明なしおりが、掌に収まる。||封存着小樱花与海蓝满天星的透明玻璃书签，温润地落进我掌心。"

    haruma "ありがとう、穂花。めちゃくちゃ綺麗だ……ずっと大事にするよ。||谢谢你，穗花。美得让人移不开眼……我会一直好好珍藏的。"

    show honoka happy at pos_center, sprite_hop with dissolve
    honoka "えへへ……先輩に下の名前で呼ばれると、ちょっと照れますね♪||嘿嘿……被前辈直接喊名字，心里有点害羞又好开心呀♪"

    "その直後、花壇の古い木棚を直していた俺のスコップが硬いものに当たった。||就在这时，我整理旧花架泥土的铲子忽然碰到了什么清脆的物件。"

    play sound "audio/sfx/sfx_windchime_magic.ogg"
    "土を払うと、淡い桜色の琉璃――二つ目の古風鈴『白桃押し花の鈴』が現れた！||拂去泥土，一枚淡樱色琉璃——第二枚古风铃“白桃押花之铃”现身了！"
    "その場で氷裂を修復し、穂花の押し花短冊を結ぶと、桃色の微光が舞い上がる。||当场修补好裂痕并系上穗花的押花短册，柔和粉金微光随即流泻开来。"

    hide honoka with dissolve

    "夕暮れ前、特訓と収穫の片付けをする時間になった。誰と残って片付けよう？||临近黄昏，该收拾花圃和甜品托盘了。要留下来陪谁一起整理呢？"

    menu:
        "穂花と花壇の水やりを仕上げる||陪穗花给海滨花圃浇最后一遍水":
            $ add_affection("honoka", 1, "风铃轻响 · 浅羽穗花 +1", "水雾折射出小小彩虹，她悄悄靠近了半步。")
            show honoka smile at pos_center with dissolve
            honoka "わぁ、シャワーの霧に小さな虹ができましたよ、先輩！||哇，喷壶的水雾里出现小小彩虹了诶，前辈！"
            "並んでジョウロを傾けるうち、穂花がそっと俺の袖口を指先で摘んだ。||并肩提着水壶浇花时，穗花轻轻用指尖扯了扯我的衣袖。"
            show honoka blush at pos_center, sprite_shy with dissolve
            honoka "先輩と過ごす夏は、どの一日も宝物みたいです……本当に。||和前辈一起度过的夏天，每一天都像闪闪发光的宝物呢……真的。"
            haruma "俺もだよ。また美味しいパンナコッタ、一緒に作ろうな。||我也是。下次再一起做草莓奶冻吧。"
            hide honoka with dissolve

        "陽菜と道具箱を花房へ運ぶ||和阳菜一起把工具箱搬回花房":
            $ add_affection("hina", 1, "风铃轻响 · 日向阳菜 +1", "并肩扛着木箱走过木阶，她的笑声清亮如风。")
            show hina happy at pos_center, sprite_hop with dissolve
            hina "せーのっ！よし、息ぴったりじゃん私たち！さすが幼馴染だねー！||一二起！好耶，咱俩默契满分！不愧是从小到大的青梅竹马！"
            "運んだ先で陽菜が俺の額の汗をタオルでぽんぽんと拭ってくれた。||放下木箱后，阳菜自然地拿毛巾替我轻轻按去额角的汗珠。"
            show hina blush at pos_center, sprite_shy with dissolve
            hina "あ、わりっ……自然すぎた？なんか急に照れてきたかも……||啊，抱歉……动作太顺手了？怎么突然觉得有点不好意思……"
            haruma "助かったよ。お礼に冷たい麦茶、注いでやるな。||谢啦。作为回礼，我去给你倒杯冰麦茶。"
            hide hina with dissolve

        "栞と二枚目の古風鈴を飾る||陪栞把第二枚古风铃挂上拱顶":
            $ add_affection("shiori", 1, "风铃轻响 · 白露栞 +1", "白桃色琉璃与她的眼眸一同闪耀着温柔微光。")
            show shiori smile at pos_center with dissolve
            shiori "二つ目の音色、すごく甘くて優しいですね。穂花さんみたいです。||第二枚古风铃的音色，好甜美又温柔，就像浅羽同学一样呢。"
            "見上げる栞の白いショールがずり落ちそうになり、俺はそっと掛け直した。||仰头张望时栞肩头的白亚麻披肩微微滑落，我伸手替她轻轻扶好。"
            show shiori blush at pos_center, sprite_shy with dissolve
            shiori "……っ。ありがとうございます。夏川くんは、いつも優しいですね。||……唔。谢谢你。夏川同学，总是这么体贴入微呢。"
            haruma "風邪ひくなよ。夕方の海風は少し涼しいからな。||别着凉了，傍晚的海风还是有点凉意的。"
            hide shiori with dissolve

        "凛音とスイーツの感想を語る||陪凛音收拾餐盘并聊甜品心得":
            $ add_affection("rion", 1, "风铃轻响 · 星野凛音 +1", "她红着脸小声承认其实最喜欢大家一起吃甜点。")
            show rion blush at pos_center, sprite_shy with dissolve
            rion "な、何よそのニヤけた顔は！甘いものは脳の疲労回復に必要だっただけ！||干、干嘛露出那种偷笑的表情！吃点甜食只是为了恢复脑力而已！"
            "そう言いつつ、凛音は丁寧に洗った皿を俺にパスしてくれる。||嘴上依旧嘴硬，凛音却把洗得亮晶晶的盘子默契地递给我擦干。"
            show rion smile at pos_center with dissolve
            rion "……でも、こうして皆で食べるおやつって、悪くないわね。||……不过，像这样大家围在一起分享下午茶，感觉还不赖呢。"
            haruma "素直に言うと可愛いじゃん。……って、怒るなって！||坦率说出来不是很可爱嘛。……喂喂，别举海绵砸我啊！"
            hide rion with dissolve

    jump common_ch06


## ============================================================================
## 第 6 章：汐见线单节电车·一日海滨合宿
## ============================================================================

label common_ch06:
    $ current_chapter = "第6章 · 汐见线单节电车·一日海滨合宿"
    $ reader_anchor("common_ch06")
    $ set_scene_meta("08.03", "汐见町 · 汐见线临海电车", "晴")

    scene bg tram_interior with tram_wipe
    play sound "audio/sfx/sfx_tram_pass.ogg"
    play music "audio/bgm/bgm_morning_tram.ogg" fadein 1.0
    show shinkai_bokeh_field

    "八月最初の週末。三つ目の古風鈴を求め、みんなで汐見線電車に乗り込んだ！||八月第一个周末，为了寻找第三枚古风铃，全员登上汐见线单节电车！"
    "木製の吊り革が揺れる車窓のすぐ外には、どこまでも青い海が広がっている。||木质扶手轻轻摇晃，车窗外紧贴着一望无际的碧蓝海岸线。"

    play sound "audio/sfx/sfx_page_turn.ogg"
    haruma "あれ、この汐見線の記念切符、裏に四季のスタンプ枠が四つもあるぞ。||咦，这张汐见线纪念车票背面，居然印着四个小小的四季印章格子。"
    show hina happy at pos_center, sprite_hop with dissolve
    hina "ほんとだ！夏は風鈴！秋も冬も春も、みんなで全部集めちゃおっ！||真的诶！夏天是风铃印章！那秋天、冬天、春天咱们也要全部集齐哦！"
    hide hina with dissolve

    scene cg common_tram with glass_flash
    $ unlock_cg("cg_common_tram")
    show shinkai_bokeh_field

    "ミント色の車体が防波堤を滑り、潮風と眩しい波しぶきが視界いっぱいに広がる！||薄荷色单节车厢滑过海堤铁轨，耀眼碧海与盛夏晨风瞬间填满视野！"

    voice "audio/voice/hina/c06_hina_01.ogg"
    hina "見て見て、海がキラキラしすぎだよー！一日海辺合宿、出発進行っ！||快看快看，海面闪得太耀眼啦！一日海滨合宿，出发前进！"

    voice "audio/voice/shiori/c06_shiori_01.ogg"
    shiori "潮の匂いと電車の揺れ……みんなで乗ると、同じ景色も違って見えますね。||海风气息和摇晃的车厢……和大家同行，连熟悉的风景都变美了呢。"

    takumi "よし！俺の特製ダジャレで車内をキンキンに冷やしてやるぜ！||好！让我用特制冷笑话把车厢冷气开到最足吧！"

    kotoha "はい却下ー！それより灯台の『潮汐ホームの鈴』、絶対見つけようね！||驳回驳回！比起冷笑话，咱们一定得找到灯塔的“潮汐站台之铃”哦！"

    $ set_scene_meta("08.03", "汐见町 · 白砂海岸", "晴")
    scene bg beach_day with ocean_dissolve
    play sound "audio/sfx/sfx_ocean_breeze.ogg"
    play music "audio/bgm/bgm_summer_daily.ogg" fadein 0.8

    "終点からすぐの白砂浜へ飛び出し、まずは夏休み全開の水遊びタイム！||跳下终点站直奔雪白沙滩，先来一场畅快淋漓的盛夏玩水时光！"
    "拓海が波打ち際で華麗にずっこけ、盛大な水しぶきを浴びて全員大爆笑。||拓海在浪花边脚底一滑摔了个四脚朝天，溅起漫天水花引得全员狂笑。"

    show honoka happy at pos_center, sprite_hop with dissolve
    voice "audio/voice/honoka/c06_honoka_01.ogg"
    honoka "あははっ、潮風が気持ちいいです！冷たいスイカ、みんなで食べましょう♪||啊哈哈，海风吹着好舒服呀！大家快来吃冰镇西瓜吧♪"

    "白砂浜に並んでかじる甘いスイカと、潮風のしょっぱさ。||在晴朗沙滩上排排坐啃着冰甜西瓜，混着海风微咸的清香。"
    play sound "audio/sfx/sfx_camera_shutter.ogg"
    "琴葉がシャッターを切った瞬間、まるで映画みたいな夏の集合写真が残った。||琴叶按下快门的刹那，一张宛如剧场版画面的盛夏大合照定格了下来。"

    hide honoka with dissolve

    $ set_scene_meta("08.03", "海湾尽头 · 白灯塔与防波堤", "黄昏")
    scene bg lighthouse_dusk with ocean_dissolve
    "その後、白灯台の古い軒下から、三つ目の古風鈴『潮汐ホームの鈴』を発見！||随后，我们在白灯塔斑驳的屋檐下，顺利寻获了第三枚“潮汐站台之铃”！"

    play sound "audio/sfx/sfx_windchime_magic.ogg"
    "俺が携帯キットで丁寧に仮補修すると、波音と重なる澄んだ和音が響いた。||我拿出随身工具箱细心做好加固修补，清越铃音便与海浪声交织成和弦。"

    $ set_scene_meta("08.03", "汐见町 · 汐见线黄昏电车", "黄昏")
    scene bg tram_interior with tram_wipe
    play sound "audio/sfx/sfx_tram_pass.ogg"
    play music "audio/bgm/bgm_dusk_tender.ogg" fadein 1.2

    "帰りの一両電車。車内は茜色の夕陽で黄金色に満たされていた。||返程的单节电车里，满车厢都被晚霞染成温柔晃眼的橘金色。"
    "遊び疲れた拓海と琴葉は奥の席でうとうとしている。俺は誰の隣に座ろう？||玩累的拓海和琴叶已经在后排打起瞌睡。摇晃的车厢里，要坐在谁身边？"

    menu:
        "窓辺で夕陽を見る陽菜の隣へ||坐到靠窗看夕阳的阳菜身旁":
            $ add_affection("hina", 1, "风铃轻响 · 日向阳菜 +1", "摇晃车厢里，她悄悄靠过来轻声笑了起来。")
            show hina smile at pos_center with dissolve
            hina "あ、晴真。ここ空いてるよ。……今日の夕陽、すっごく綺麗だね。||啊，晴真，这边空着哦。……今天的海上晚霞，美得像梦一样呢。"
            "電車の揺れで肩が軽く触れ、陽菜は指先でレモン色のガラス玉を撫でた。||电车轻轻一晃，我们的肩膀挨在一起，阳菜摩挲着包上的柠檬玻璃珠。"
            show hina blush at pos_center, sprite_shy with dissolve
            hina "……ずっと、このまま終わらない夏休みだったらいいのにね、晴真。||……要是这个暑假能一直这样不要结束，该有多好呀，晴真。"
            haruma "終わっても、来年もまた同じ電車に乗ればいいさ。||就算结束了，明年夏天咱们也一起坐这趟电车不就好了。"
            hide hina with dissolve

        "海を静かに眺める栞の隣へ||坐到静静望海的栞身旁":
            $ add_affection("shiori", 1, "风铃轻响 · 白露栞 +1", "晚霞映在她的银蓝长发上，距离近得能听见呼吸。")
            show shiori neutral at pos_center with dissolve
            shiori "……夏川くん。今日は本当に、絵日記に描きたいくらい楽しかったです。||……夏川同学，今天真的开心到想画进夏日绘日记里呢。"
            "少し眠たげに目を細めた栞の頭が、こくりと俺の肩に傾きそうになる。||带着几分倦意微眯双眼的栞，脑袋轻轻一点差点靠上我的肩膀。"
            show shiori blush at pos_center, sprite_shy with dissolve
            shiori "っ、すみません……あなたの隣にいると、つい安心してしまって。||唔、抱歉……待在你身边时，不知不觉就会彻底放松下来。"
            haruma "降りる駅まで起こさないから、少し休んでていいぞ。||到站前我不会吵你的，稍微靠一会儿没关系。"
            hide shiori with dissolve

        "しおり帳を眺める穂花の隣へ||坐到轻翻押花手账的穗花身旁":
            $ add_affection("honoka", 1, "风铃轻响 · 浅羽穗花 +1", "夕阳落在她弯起的眼睫与粉白发夹上，甜得心动。")
            show honoka smile at pos_center with dissolve
            honoka "先輩♪ 今日浜辺で拾った小さな貝殻、見ていただけますか？||前辈♪ 能帮我看看今天在海边捡到的小贝壳吗？"
            "身を寄せ合って手のひらを覗き込むと、白桃みたいな優しい香りが漂った。||凑近一起看她掌心的小贝壳时，一缕淡淡的白桃清香萦绕鼻尖。"
            show honoka blush at pos_center, sprite_shy with dissolve
            honoka "あの、先輩……いつか二人だけでも、この電車に乗ってみたいです。||那个，前辈……以后有机会的话，我也想只和前辈两个人坐这趟电车。"
            haruma "いいな。その時は穂花の行きたい海辺へ案内するよ。||好主意。到时候就去穗花最想看的那片海吧。"
            hide honoka with dissolve

        "腕を組んで外を見る凛音の隣へ||坐到抱着手臂看窗外的凛音身旁":
            $ add_affection("rion", 1, "风铃轻响 · 星野凛音 +1", "嘴上嫌挤，却悄悄往这边挪近了半寸。")
            show rion surprised at pos_center, sprite_shy with dissolve
            rion "なっ、他にも席空いてるじゃない！わざわざ隣じゃなくても……||喂、其他位子不是还空着嘛！干嘛偏偏坐我旁边……"
            "と言いながらも、凛音は窓際へ少し寄って俺の座る場所を空けてくれた。||话虽如此，凛音还是往窗边轻轻挪了挪，给我让出宽敞的空位。"
            show rion blush at pos_center with dissolve
            rion "……ねえ夏川。来週の中間審査、絶対に通してみせるからね。約束よ。||……呐夏川，下周镇公所的中期审核，咱们绝对要顺利通过哦。拉钩。"
            haruma "ああ、約束だ。最強の計画係がついてるんだからな。||嗯，一言为定。毕竟有咱们最强的企划官坐镇嘛。"
            hide rion with dissolve

    jump common_ch07


## ============================================================================
## 第 7 章：暴雨之夜，玻璃穹顶下的守望
## ============================================================================

label common_ch07:
    $ current_chapter = "第7章 · 暴雨之夜，玻璃穹顶下的守望"
    $ reader_anchor("common_ch07")
    $ set_scene_meta("08.08", "汐见町 · 临海避雨小站", "骤雨")

    scene bg station_rain with ocean_dissolve
    play sound "audio/sfx/sfx_rain_glass.ogg"
    play music "audio/bgm/bgm_storm_resolve.ogg" fadein 1.0

    "八月上旬。晴れ続きだった空が一転し、台風崩れの激しい夕立が汐見町を襲った。||八月上旬，连日晴空骤变，台风边缘的盛夏暴雨突袭了汐见町。"
    "雨宿りの木造駅舎で落ち合った俺たちは、顔を見合わせて同じ言葉を叫んだ。||在木质避雨小站汇合的我们，对视一眼异口同声喊出同一句话——"

    haruma "――ガラス花房の天窓と、直したばかりの古風鈴が危ない！||——旧玻璃花房的天窗，还有刚修好的古风铃有危险！"

    "傘を差して海角の坂を駆け上がり、全員で必死に天窓と棚を補強した。||撑着伞冲上海角坡道，大家齐心协力用防水布和木板加固天窗与风铃架。"

    $ set_scene_meta("08.08", "海角山丘 · 旧玻璃花房", "暴雨夜")
    scene bg conservatory_night with dream_fade
    play sound "audio/sfx/sfx_rain_glass.ogg"

    "その直後、バチンと音がして照明が落ちた。町の一部が停電したらしい。||刚忙完抢险，啪嗒一声灯光全灭，镇上似乎局部停电了。"

    scene cg common_rain with glass_flash
    $ unlock_cg("cg_common_rain")
    play music "audio/bgm/bgm_rain_hope.ogg" fadein 1.2
    show glass_shimmer_dust

    "俺と宗介さんでランタンを灯すと、雨粒の流れるドームが幻想的に浮かび上がった。||我和老站长点亮暖黄露营灯，雨幕滑落的玻璃穹顶宛如梦境般温柔。"
    "嵐の夜なのに、肩を寄せ合うみんなの笑い声が何よりの傘になっていた。||明明窗外暴雨倾盆，并肩同檐的欢声笑语却成了最温暖的避风港。"

    kotoha "こういう夜こそ！温かい麦茶片手に『真夏のぶっちゃけカード』やろうよ！||这种雨夜最适合喝着热麦茶，玩一把“盛夏真心话纸牌局”啦！"

    scene bg conservatory_night with ocean_dissolve
    "琴葉の提案で始まった和やかなゲームの中、みんなの笑顔の奥の本音がこぼれる。||在琴叶提议的轻松纸牌游戏里，大家先闹成一团，笑声渐柔后流露出心声。"

    takumi "ほら、次は俺の番だぞ！『今一番食べたいもの』――そりゃ海辺の焼きそば！||好，轮到我抽牌啦！“现在最想吃的东西”——那肯定是海边炒面！"

    kotoha "もー、拓海ったら色気ゼロ！ほら、次からはもっと真面目なカードね♪||真是的，拓海你一点情调都没有！好了，下一轮抽认真一点的题卡哦♪"

    "白猫のラムネがトランプの端をちょいちょい叩き、みんなから柔らかな笑いが漏れる。||白猫波子拿小肉垫轻轻拍着纸牌边缘，惹得大家会心轻笑。"
    "雨音がガラスのドームを優しく叩く中、カードを引いた四人がぽつりと呟いた。||雨滴轻柔敲打着玻璃穹顶，依次翻开纸牌的四位少女轻声诉起心底话。"

    show hina sad at pos_left with dissolve
    voice "audio/voice/hina/c07_hina_01.ogg"
    hina "……私、みんなと離れ離れになりたくないな。ずっと汐見にいたいよ。||……我呀，一点都不想和大家分开。好想一直留在汐见町哦。"

    "一瞬だけ寂しそうに笑って、陽菜はレモン色のガラス玉をきゅっと握った。||阳菜极短暂地露出一丝落寞笑意，指尖悄悄攥紧了柠檬色玻璃珠。"

    show shiori sad at pos_center with dissolve
    voice "audio/voice/shiori/c07_shiori_01.ogg"
    shiori "最後の『星汐の主鈴』……本当に、私の手で鳴らしていいのでしょうか。||最后那枚“星汐主铃”……真的可以由我的手让它响起来吗？"

    "そう呟いて、栞はそっと胸元のガラスプリズムを細い指先で包み込んだ。||轻声呢喃着，栞纤细的手指轻轻包住了挂在胸前的多面玻璃棱镜。"

    show honoka sad at pos_right with dissolve
    voice "audio/voice/honoka/c07_honoka_01.ogg"
    honoka "私、体力はあんまりないけど……みんなの足だけは引っ張りたくないんです。||我虽然体力不算太好……但无论如何都不想拖大家的后腿呢。"

    "そう言って微笑む穂花は、ほんの少し疲れた手首を膝の上で隠すように握った。||浅浅笑着的穗花，不动声色把微微泛酸的手腕藏在了膝盖上。"

    hide hina with dissolve
    hide shiori with dissolve
    hide honoka with dissolve

    "ふとゴロゴロと遠い雷鳴が響き、凛音が小さく肩を震わせて手紙を隠した。||窗外忽然滚过一声遥远闷雷，凛音肩头微微一颤，下意识收起一封旧信。"

    show rion surprised at pos_center, sprite_shock with dissolve
    voice "audio/voice/rion/c07_rion_01.ogg"
    rion "ひゃっ！？……な、雷なんか怖くないわよ！ただちょっと驚いただけ！||呀啊！？……才、才不是怕打雷呢！只是刚好被吓了一跳而已！"

    show rion sad at pos_center with dissolve
    "けれど一瞬だけ伏せた瞳に、昔の仲間からの手紙を気にする切なさが滲んだ。||只是那双低垂了一瞬的眼眸里，仍藏着对旧友来信的一丝隐约忐忑。"

    play sound "audio/sfx/sfx_page_turn.ogg"
    "急いで閉じた楽譜ファイルの扉裏に、淡い鉛筆の励まし文字がちらりと見えた。||她慌忙合上乐谱夹时，扉页内侧一闪而过一行泛淡的铅笔鼓励字迹。"
    show rion blush at pos_center, sprite_shy with dissolve
    rion "な、何見てるのよ！ただの昔の練習メモなんだから、気にしないで！||看、看什么看呀！只是以前随手夹的练习便签而已，别多管闲事！"

    haruma "大丈夫だ、みんな。一人で抱え込まなくていい。俺たちが一緒だろ？||放心吧，大家。谁都不用一个人硬扛，咱们不是并肩作战的伙伴吗？"
    haruma "どんな悩みも、この夏のうちにみんなで笑い飛ばしてやろうぜ。||不管是怎样的烦恼，这个夏天咱们一起笑着把它们全部吹散吧。"

    hide rion with dissolve
    "ランタンの柔らかな灯りに包まれ、誰も傷つかない穏やかな夜が更けていった。||在暖黄露营灯的柔和微光里，这个彼此依偎守护的雨夜渐渐深沉。"

    $ set_scene_meta("08.09", "汐见町 · 临海避雨小站", "雨霁彩虹")
    scene bg station_rain with sunlight_fade
    play sound "audio/sfx/sfx_ocean_breeze.ogg"
    show shinkai_bokeh_field

    "夜明けとともに雨は上がり、濡れた線路と青い海の上にくっきり虹が架かった。||破晓时分暴雨初歇，湿润铁轨与蔚蓝海面之上，一道清澈彩虹横跨天际。"

    $ set_scene_meta("08.09", "海角山丘 · 旧玻璃花房", "雨后晴")
    scene bg conservatory_day with ocean_dissolve
    play sound "audio/sfx/sfx_windchime_magic.ogg"
    play music "audio/bgm/bgm_conservatory.ogg" fadein 1.0
    show glass_shimmer_dust

    "朝日を受けた花房で、これまでに直した三つの古風鈴が一斉に共鳴し始めた！||晨光倾泻进花房的刹那，此前修好的三枚古风铃竟依次清脆共鸣！"
    "その澄んだ響きに導かれるように、天窓の梁の隙間から淡い光がこぼれ落ちる。||顺着澄澈和声的指引，天窗木梁的缝隙深处悄然漏出一缕微光。"

    show shiori surprised at pos_center with dissolve
    shiori "……あそこです、夏川くん！あれが、最後の『星汐の主鈴』……！||……在那里，夏川同学！那就是最后一枚“星汐主铃”……！"

    "手に取ると、深い氷裂が幾筋も入った一番大きな琉璃風鈴だった。||捧在掌心，那是一枚有着道道深邃冰裂、却美得屏息的巨大琉璃风铃。"
    "まだ声は出ないけれど、きっとこの夏の想いが届けば目覚めてくれるはずだ。||虽然它此刻尚且沉寂无声，但只要盛夏的真挚心意抵达，它一定会苏醒。"

    hide shiori with dissolve

    jump common_ch08
