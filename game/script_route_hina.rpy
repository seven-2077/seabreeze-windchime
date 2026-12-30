## ============================================================================
## 《汐见风铃与盛夏微光》 — 日向阳菜 个人线
## 路线标题：《向阳坡道的盛夏约定》
## 入口标签：route_hina_start
## ============================================================================

label route_hina_start:
    $ active_route = "hina"
    $ current_chapter = "阳菜线 Ch.1 · 比波子汽水更冒泡的心跳"
    $ reader_anchor("route_hina_start")
    $ set_scene_meta("08.21", "汐见线 · 临海单节电车", "黄昏")
    $ show_hud_ribbon = True

    stop music fadeout 1.2
    scene bg tram_interior with sunlight_fade
    play sound "audio/sfx/sfx_tram_pass.ogg"
    play music "audio/bgm/bgm_dusk_tender.ogg" fadein 1.5

    narrator "昨夜、星降る坂道で陽菜に追いつき、今日一緒に買い出しへ行く約束を交わした。||昨晚在星光坡道追上阳菜时，我们约好今天结伴去邻镇置办风铃材料。"
    narrator "あの瞬間の胸の高鳴りを抱えたまま、気づけばもう帰り道の黄昏時だ。||怀揣着昨夜尚未平息的心跳，不知不觉已到了乘车归来的黄昏时分。"
    narrator "夕陽が車窓をオレンジ色に染め、単節電車が海沿いを走る。||夕阳将车窗染成橘色，单节电车沿着海岸缓缓行驶。"
    narrator "風鈴展用の向日葵ビーズを買い終えた帰り道、車内は静かだ。||买完风铃展用的向日葵玻璃珠踏上归途，车厢里格外安静。"
    narrator "隣に座る陽菜が、電車の揺れに合わせて小さく肩を寄せてきた。||坐在身旁的阳菜，随着电车的轻晃将头轻轻靠上了我的肩膀。"

    show hina neutral at pos_center, sprite_breathe with dissolve
    narrator "規則正しい寝息と、少しだけ甘い柑橘の香りが頬をかすめる。||平稳的呼吸声与淡淡的柑橘甜香，轻轻拂过我的脸颊。"
    narrator "いつも先頭を走る太陽みたいな幼馴染の、珍しく無防備な寝顔だ。||总是冲在最前头、宛如太阳般的青梅竹马，此刻睡颜难得毫无防备。"

    haruma "……もうすぐ汐見駅だよ、陽菜。||……马上就要到汐见站了哦，阳菜。"

    show hina surprised at pos_center, sprite_shock with dissolve
    hina "ふぇっ！？　ご、ごめん晴真、私また寝ちゃってた！？||呜哇！？对、对不起晴真，我是不是又睡着了！？"
    haruma "いいって。朝から展示ボード作りで走り回ってたんだろ。||没事啦。你从早到晚都在为展板到处奔波，早就累坏了吧。"

    show hina blush at pos_center, sprite_shy with dissolve
    hina "だって、晴真の肩がちょうどいい高さで……って、何言ってるの私！||因为晴真的肩膀刚好高度很合适……不对，我在胡说什么呀！"
    narrator "耳まで真っ赤にして笑うのに、窓の外を見た瞬間、瞳が少し揺れた。||她红着耳朵笑起来，可望向窗外海面的瞬间，眼眸却微微一颤。"
    narrator "帆布バッグのレモン色のビー玉を、陽菜の指先がそっと撫でる。||阳菜的指尖，无意识地轻轻摩挲着帆布包上的柠檬色玻璃珠。"

    show hina neutral at pos_center with dissolve
    voice "audio/voice/hina/rhina_01.ogg"
    hina "ねえ晴真……今年の夏、すごく綺麗すぎて、終わるのが少し怖いよ。||呐晴真……今年的夏天太美好了，我有点害怕它就这样结束呢。"

    haruma "陽菜……？||阳菜……？"
    hina "風鈴展が終わったら、二学期が始まって……色々変わっちゃうのかな。||风铃展结束之后，新学期就会开始……很多事是不是都会改变呢。"
    narrator "いつもの明るい声の奥に、ずっと隠していた小さな震えが混じる。||一向明朗的声音深处，夹杂着她藏了许久的细微颤抖。"
    narrator "電車が汐見駅に停まり、俺は迷わず陽菜の手首をそっと引いた。||电车停靠在汐见站，我毫不犹豫地轻轻牵起阳菜的手腕。"

    play sound "audio/sfx/sfx_tram_pass.ogg"
    $ set_scene_meta("08.21", "汐见町 · 碧海坡道", "晚霞")
    scene bg slope_dusk with tram_wipe
    play sound "audio/sfx/sfx_ocean_breeze.ogg"
    play music "audio/bgm/bgm_sunset_confession.ogg" fadein 1.5

    narrator "海へ伸びる潮風坂は、燃えるような茜色の夕焼けに包まれていた。||通往大海的碧海坡道，被燃烧般的茜色晚霞温柔笼罩。"
    show hina surprised at pos_center with dissolve
    hina "わっ、晴真、急に引っ張ってどうしたの？||哇，晴真，突然拉着我走是怎么了呀？"

    haruma "陽菜。さっきの言葉、俺にもちゃんと答えさせてほしい。||阳菜。刚才那句话，请让我也认真回答你一次。"
    haruma "夏が終わっても、俺は陽菜の隣から離れるつもりなんてない。||就算夏天结束了，我也绝对没有打算离开阳菜的身边。"

    show hina neutral at pos_center with dissolve
    hina "……そりゃあ、十年も幼馴染なんだから、当たり前でしょ？||……那当然啦，我们都当了十年青梅竹马嘛。"
    haruma "いや、幼馴染のままじゃ、もう足りないんだ。||不，只当青梅竹马，已经远远不够了。"

    show hina surprised at pos_center, sprite_shock with dissolve
    hina "え……っ！？||欸……！？"
    narrator "海風が陽菜の蜂蜜色の髪を揺らし、向日葵の髪飾りが夕日に光る。||海风拂起阳菜蜂蜜色的发丝，向日葵发饰在夕阳下闪烁微光。"
    narrator "胸の奥の鼓動がうるさいくらい響く。今なら、真っ直ぐ伝えられる。||胸口的心跳声响得近乎震耳。如果是此刻，我一定能坦率说出口。"

    menu:
        "「陽菜のことが、一人の女の子として好きだ」||「我喜欢阳菜，是把你当成唯一珍视的女孩那样喜欢」":
            $ add_affection("hina", 1, "风铃轻响 · 心意微光 +1", "「夕阳坡道上的直球告白，比波子汽水更令人心跳。」")
            haruma "俺、陽菜のことが好きだ。これからも一番近くで笑ってほしい。||我喜欢你，阳菜。从今往后，我也想在最近的地方看你展露笑颜。"
        "「この手を離したくない。俺の恋人になってほしい」||「我不想放开这只手。请做我的恋人吧，阳菜」":
            $ add_affection("hina", 1, "风铃轻响 · 心意微光 +1", "「十指紧扣的温度，吹散了藏在心底的盛夏不安。」")
            haruma "陽菜の手、ずっと握っていたいんだ。俺の恋人になってくれないか。||我想一直握着阳菜的手。你愿意成为我的恋人吗？"

    play sound "audio/sfx/sfx_heart_warm.ogg"
    show hina blush at pos_center, sprite_shy with dissolve
    narrator "陽菜の頬が一気に夕焼けよりも赤く染まり、瞳に涙がじわりと浮かぶ。||阳菜的脸颊瞬间染得比晚霞还要红透，眼眶里悄悄泛起晶莹水光。"
    narrator "俺が親指で目元の雫をそっと拭うと、彼女は小さく息を呑んだ。||当我用拇指轻轻拭去她眼角的泪珠时，她不由得屏住了呼吸。"

    voice "audio/voice/hina/rhina_02.ogg"
    hina "ず、ずるいよ晴真……そんな真っ直ぐ言われたら、泣いちゃうじゃん！||太、太狡猾了啦晴真……你这么直球地说出来，我会哭出来的呀！"

    show hina happy at pos_center, sprite_hop with dissolve
    narrator "そう叫んだ次の瞬間、陽菜は勢いよく俺の胸へ飛び込んできた。||喊出这句话的下一秒，阳菜便一头扎进了我的怀里。"
    narrator "腕の中に伝わる温もりと、トクトクと弾む小さな心臓の音。||怀中传来的炽热温度，与她如小鹿般扑通乱跳的心跳声清晰可闻。"

    voice "audio/voice/hina/rhina_03.ogg"
    hina "私も大好き！ずっと前から、晴真のことが一番大好きだったんだよ！||我也最喜欢你了！从好早以前开始，我就最喜欢晴真了呀！"

    haruma "……うん。ようやく同じ気持ちになれたな。||……嗯。我们终于彻底心意相通了呢。"
    show hina blush at pos_center with dissolve
    hina "えへへ……ラムネのビー玉より、繋いだ手の方がずっとドキドキするね。||嘿嘿……比起波子汽水里的玻璃珠，牵着你的手更让我心跳不停呢。"
    narrator "茜色の坂道に伸びる二つの影は、そのまま離れず寄り添っていた。||茜色坡道上拉长的两道身影，就这样紧紧依偎着久久没有分开。"

    ## ------------------------------------------------------------------------
    ## 第 2 章：恋人初日与抽屉里的秘密
    ## ------------------------------------------------------------------------

label reader_hina_2:
    $ current_chapter = "阳菜线 Ch.2 · 恋人初日与抽屉里的秘密"
    $ reader_anchor("reader_hina_2")
    $ set_scene_meta("08.23", "汐见町 · 潮风商店街", "晴")
    scene bg shopping_street_day with sunlight_fade
    play music "audio/bgm/bgm_hina_theme.ogg" fadein 1.2

    narrator "恋人になって二日目の午後。俺と陽菜は買い出し兼デートに出かけた。||成为恋人的第二天午后，我和阳菜借着采购的名义开启了初次约会。"
    show hina happy at pos_center, sprite_hop with dissolve
    hina "晴真、見て見て！塩バニラとレモンのダブルアイスだって！||晴真快看快看！是海盐香草配柠檬的双球冰淇淋哦！"
    haruma "また勢いよく食べて頭キーンってなるなよ？||别又吃得太急，结果冻到抱头喊疼啊。"

    show hina blush at pos_center with dissolve
    hina "もー、今日は恋人同士なんだから、半分こすれば平気だもん！||真是的，今天我们可是恋人嘛，两个人分着吃就不会凉到啦！"
    narrator "陽菜がスプーンを差し出してきて、俺は少し照れながら口を開けた。||阳菜红着脸递来小勺，我略微有些害羞地张口尝了一口。"
    haruma "……うまい。ちょっとしょっぱくて甘い。||……真好吃。咸咸甜甜的，很有夏天的味道。"

    voice "audio/voice/hina/rhina_04.ogg"
    hina "えへへ、晴真が彼氏って、まだ夢みたい……もう一回手、繋いでいい？||嘿嘿，晴真成了我男朋友，感觉还像做梦一样……能再牵一次手吗？"

    haruma "何回でもどうぞ。||想牵多少次都可以。"
    narrator "指先を絡めたその時、アーケードの向こうから聞き慣れた声が飛んだ。||就在我们十指相扣的瞬间，拱廊对面传来了无比熟悉的声音。"

    takumi "おっ、お邪魔虫参上……じゃなくて、完全に新婚の空気じゃん！||哦，电灯泡闪亮登场……不对，这完全是新婚燕尔的氛围嘛！"
    kotoha "こら拓海、空気を読んで！陽菜、晴真くん、本当におめでとう！||喂拓海，看点气氛啦！阳菜、晴真君，真的恭喜你们俩！"

    show hina blush at pos_midleft, sprite_shy with dissolve
    show rion smile at pos_midright with dissolve
    rion "ふーん、十年越しにしては上出来ね。陽菜を泣かせたら許さないから。||哼，磨蹭了十年才告白也算不错啦。晴真你要是敢弄哭阳菜，我可饶不了你。"
    hina "り、凛音まで！もう、みんな冷やかしすぎだよー！||连、连凛音也这样！真是的，大家也太会打趣人啦！"
    kotoha "穂花ちゃんと栞ちゃんも、花房でお祝いケーキ作ろうって張り切ってたよ。||穗花和栞也超开心的，正在花房商量要给你们做庆祝甜点呢。"
    rion "じゃ、私たちは邪魔しないわ。デート、ちゃんと楽しみなさいよ。||好啦，我们就不当电灯泡了。给我好好享受约会哦。"

    hide rion with dissolve
    show hina smile at pos_center with dissolve
    narrator "温かく背中を押して去っていく仲間たちを見送り、胸がじんわり温まる。||目送着温暖祝福后爽快离去的伙伴们，我心里涌上一阵融融暖意。"

    $ set_scene_meta("08.23", "汐见町 · 白沙滩与向阳坡道", "晴")
    scene bg beach_day with sunlight_fade
    play sound "audio/sfx/sfx_ocean_breeze.ogg"
    narrator "午後は白砂浜から海風坂まで歩き、冷えたラムネ瓶で二人だけの乾杯をした。||午后我们从白沙滩漫步到碧海坡道，举起冰凉的弹珠汽水轻轻碰杯。"
    play sound "audio/sfx/sfx_glass_clink.ogg"

    $ unlock_cg("cg_hina_sunflower")
    scene cg hina_sunflower with sunlight_fade
    show shinkai_bokeh_field
    play sound "audio/sfx/sfx_camera_shutter.ogg"

    hina "へへっ、晴真、今の写真ぜったい綺麗に撮れたよね？ラムネも海もキラキラだよ！||嘿嘿，晴真，刚才那张肯定拍得超美对吧？汽水和大海都在闪闪发光呢！"
    haruma "ああ、向日葵より眩しい笑顔がバッチリ収まったぞ。||嗯，比向日葵还要耀眼的笑颜，完完整整定格进胶片里了。"
    hina "みんな優しいね……この町のみんなが、やっぱり大好きだなあ。||大家都好温柔啊……我果然最喜欢这个小镇上的每一个人了。"
    narrator "そう笑う陽菜の横顔が、一瞬だけ切なそうに陰った気がした。||这样笑着的阳菜，侧脸却仿佛在一瞬间掠过了一抹不易察觉的落寞。"

    $ set_scene_meta("08.25", "海角山丘 · 旧玻璃花房", "午后")
    scene bg conservatory_day with ocean_dissolve
    play music "audio/bgm/bgm_conservatory.ogg" fadein 1.2

    narrator "二日後の午後。花房で風鈴展のフィルム写真パネルを整理していた。||两天后的午后，我们在旧玻璃花房整理着风铃展的胶片照片展板。"
    narrator "陽菜が麦茶を汲みに行った隙に、俺は机のスケッチ袋を持ち上げた。||趁着阳菜去倒冰麦茶的空档，我顺手拿起桌上的素描文件夹。"

    play sound "audio/sfx/sfx_page_turn.ogg"
    narrator "その拍子に、一枚の白い封筒がヒラリと木床へ滑り落ちる。||就在这时，一只折叠整齐的白色信封悄然滑落到了木地板上。"
    haruma "あれ、陽菜の落とし物か……？『転校手続きのご案内・東京』……？||咦，是阳菜掉的东西吗……「转学手续指南·东京」……？"

    stop music fadeout 1.0
    show hina surprised at pos_center, sprite_shock with dissolve
    hina "は、晴真……っ！それは……見ないで……！||晴、晴真……！那个……别看……！"
    narrator "戻ってきた陽菜が慌てて封筒を抱きしめ、その場に立ち尽くした。||端着麦茶回来的阳菜慌忙将信封抱在怀里，整个人僵在了原地。"
    play music "audio/bgm/bgm_rain_hope.ogg" fadein 1.2

    haruma "陽菜……東京に、引っ越す話があるのか？||阳菜……你家里，有要搬去东京的打算吗？"
    show hina sad at pos_center with dissolve
    narrator "陽菜は俯き、バッグのレモン色ビー玉をぎゅっと握りしめた。||阳菜深深低下头，手指用力攥紧了包上的柠檬色玻璃珠。"

    voice "audio/voice/hina/rhina_05.ogg"
    hina "お父さんの転勤で、秋には東京へって……でも、言えなかったの。||爸爸工作调动，说秋天要搬去东京……可我一直没敢说出口。"

    hina "せっかくみんなで花房を守ろうとしてるのに、水を差したくなくて……。||大家明明都在拼命守护玻璃花房，我不想扫了所有人的兴……"
    hina "それに晴真と両想いになれたのに、離れるなんて……本当は嫌だよ。||而且好不容易才和晴真两情相悦，要我离开这里……我真的好舍不得。"
    narrator "ポロポロと零れ落ちる涙を、陽菜は袖で必死に拭おうとする。||大颗泪珠止不住地滑落，阳菜却还拼命想用衣袖把它们擦干。"
    narrator "太陽みたいに笑う裏側で、ずっと一人でこの不安を抱えていたのだ。||在如太阳般灿烂的笑容背后，她竟独自吞下了这么沉重的不安。"

    play sound "audio/sfx/sfx_footsteps_wood.ogg"
    narrator "俺は一歩踏み出し、震える陽菜の肩を七色の稜光の中でそっと抱きしめた。||我迈前一步，在玻璃穹顶洒下的七彩棱光中，轻轻将颤抖的阳菜拥入怀中。"

    menu:
        "「一人で抱え込むなよ。俺が一緒に方法を探すから」||「别一个人硬撑了。我会陪你一起想办法的」":
            $ add_affection("hina", 1, "风铃轻响 · 心意微光 +1", "「在七彩棱光中紧紧相拥，彼此就是最安心的归宿。」")
            haruma "もう隠さなくていい。俺も陽菜と離れたくないんだ、一緒に考えよう。||不用再藏着掖着了。我也绝不想和你分开，我们一起面对吧。"
        "「陽菜の本当の本音を、俺には全部ぶつけていいんだぞ」||「阳菜心底最真实的想法，全部向我倾诉出来就好」":
            $ add_affection("hina", 1, "风铃轻响 · 心意微光 +1", "「不必再勉强扮成小太阳，在我面前尽情撒娇就好。」")
            haruma "強いふりなんてしなくていい。俺の前では、わがまま言ったっていいんだ。||不用再强装坚强了。在我面前，你可以尽情任性、说出真正的心愿。"

    show hina blush at pos_center, sprite_shy with dissolve
    hina "……晴真のバカ。そんなに優しくされたら、もっと甘えたくなっちゃうよ……。||……晴真大笨蛋。你这么温柔的话，我会更想一直依赖你的……"
    haruma "いくらでも甘えてくれ。まずは、陽菜自身の願いを聞かせてほしい。||想怎么依赖都可以。首先，我想听听阳菜你自己真正的愿望。"

    ## ------------------------------------------------------------------------
    ## 第 3 章：柠檬玻璃珠里的真心话
    ## ------------------------------------------------------------------------

label reader_hina_3:
    $ current_chapter = "阳菜线 Ch.3 · 柠檬玻璃珠里的真心话"
    $ reader_anchor("reader_hina_3")
    $ set_scene_meta("08.26", "海角山丘 · 旧玻璃花房", "黄昏")
    scene bg conservatory_dusk with ocean_dissolve
    play sound "audio/sfx/sfx_windchime_magic.ogg"
    show glass_shimmer_dust
    with glass_flash

    narrator "無風の花房で、俺たちが子供の頃に作ったレモン色の風鈴が澄んだ音を立てた。||无风的玻璃花房里，我们儿时一起做的柠檬色风铃忽然发出清越的颤音。"
    narrator "金青の微光が揺れた瞬間、懐かしいレモンの香りと昔の記憶が胸を掠めた。||金蓝微光轻晃的刹那，记忆里柠檬汽水的清香与儿时并肩看海的余韵掠过心头。"

    show hina surprised at pos_center with dissolve
    hina "あ……風鈴が、鳴ってる……？||啊……风铃，自己响起来了……？"
    haruma "ビー玉を握るその手と、海を見る目……本当はこの町に残りたいんだろ？||看你一直攥着玻璃珠、又舍不得移开看海的眼神……其实你想留在这里对吧？"

    show hina blush at pos_center with dissolve
    voice "audio/voice/hina/rhina_06.ogg"
    hina "うん……！私、逃げたくない。お父さんとお母さんに、ちゃんと話したい！||嗯……！我不想再逃避了。我想认认真真地和爸爸妈妈谈一次！"

    haruma "よし。じゃあ今夜、俺も一緒に頭を下げに行こう。||好。那今晚，我也陪你一起去郑重拜托叔叔阿姨。"
    haruma "学費の奨学金も、寮や親戚宅の下宿計画も、全部二人で書き出そうぜ。||住校或者寄宿亲戚家的生活安排、学习计划，我们俩一起写得明明白白。"

    show hina happy at pos_center, sprite_hop with dissolve
    hina "晴真……！ありがとう、一人じゃ無理だったけど、一緒なら言えるよ！||晴真……！谢谢你，一个人我绝对不敢，但有你在身边我就一定说得出口！"

    narrator "その夜、俺と陽菜は手書きの生活計画表を携え、日向家の居間で正座した。||那天晚上，我和阳菜带着手写得密密麻麻的生活计划表，在日向家客厅端正跪坐。"
    narrator "陽菜が涙を堪えながら『この夏と仲間と晴真を大切にしたい』と語った時――||当阳菜忍着泪水认真说出「我想珍惜这个夏天、伙伴们，还有晴真」时——"
    narrator "厳しい顔をしていたお父さんが、ふっと目を細めて大きく頷いてくれたのだ。||原本神情严肃的阳菜父亲，终于柔和地眯起眼睛，郑重地点了点头。"

    $ set_scene_meta("08.27", "旧玻璃花房 · 盛夏琉璃风铃展", "星夜")
    scene bg conservatory_night with dream_fade
    play music "audio/bgm/bgm_festival.ogg" fadein 1.5
    play sound "audio/sfx/sfx_windchime_magic.ogg"
    show glass_shimmer_dust

    narrator "そして迎えた八月二十七日――盛夏琉璃風鈴展の夜。||终于迎来了八月二十七日——盛夏琉璃风铃展璀璨启幕的夜晚。"
    narrator "数百の風鈴が灯火に煌めき、町じゅうの人々が花房の存続を祝福した。||数百枚琉璃风铃在暖灯下熠熠生辉，全镇居民都为玻璃花房的保留欢呼喝彩。"

    show shiori smile at pos_left with dissolve
    show honoka happy at pos_center with dissolve
    show rion smile at pos_right with dissolve
    shiori "陽菜さん、汐見町に残れることになって、本当に良かったです。||阳菜，听说你能留在汐见町念完高中，真是太好了。"
    honoka "先輩と陽菜先輩の笑顔を見ていたら、穂花まで幸せになります！||看到前辈和阳菜学姐这么幸福的笑容，穗花也觉得好开心呢！"
    rion "明日の片付けは私たちに任せなさい。二人でゆっくり海でも見てきたら？||明天的收尾工作就交给我们吧。你们俩难得有空，去海边好好逛逛如何？"
    sosuke "ハハハ、若い連中の夏はまだまだこれからだ。行ってこい、晴真！||哈哈哈，年轻人的夏天才刚刚开始呢。去吧，晴真！"

    hide shiori with dissolve
    hide honoka with dissolve
    hide rion with dissolve

    $ set_scene_meta("08.28", "汐见町 · 碧海坡道", "夕阳")
    stop music fadeout 1.0
    scene bg slope_dusk with sunlight_fade
    play music "audio/bgm/bgm_miracle_epilogue.ogg" fadein 1.5
    play sound "audio/sfx/sfx_ocean_breeze.ogg"

    narrator "展示会の翌日、茜色の海風が吹き抜ける潮風坂。||风铃展次日，茜色海风拂过长长的碧海坡道。"
    narrator "陽菜は俺の手をぎゅっと掴むと、向日葵の髪飾りを揺らして坂を駆け出した。||阳菜紧紧握住我的手，晃动着向日葵发饰，迎着夕阳在坡道上轻快奔跑起来。"

    $ unlock_cg("cg_hina_confession")
    scene cg hina_confession with sunlight_fade
    show shinkai_bokeh_field
    play sound "audio/sfx/sfx_windchime_soft.ogg"

    voice "audio/voice/hina/rhina_07.ogg"
    hina "やったあ――！晴真、私まだずっとここにいられるんだよ！||太好啦——！晴真，我以后还能一直留在这里陪着你哦！"

    narrator "逆光の中で振り返った陽菜は、どの向日葵よりも眩しく笑っていた。||在逆光中回眸的阳菜，笑得比盛夏任何一朵向日葵都要耀眼夺目。"
    haruma "ああ。来年の夏も、その次の夏も、ずっと一緒だ。||嗯。明年的夏天，还有之后的每一个夏天，我们都一直在一起。"
    narrator "息を弾ませながら立ち止まり、俺たちは自然と額をそっと寄せ合った。||我们在海风里喘着微气停下脚步，自然而然地轻轻抵住了彼此的额头。"

    voice "audio/voice/hina/rhina_08.ogg"
    hina "ねえ晴真……約束のしるし、今ここで、してもいい……？||呐晴真……当作约定的印记，现在在这里，可以亲一下吗……？"

    play sound "audio/sfx/sfx_heart_warm.ogg"
    narrator "そっと目を閉じた陽菜の唇に、俺は優しく口づけを落とした。||望着轻轻闭上双眼的阳菜，我温柔地吻上了她的唇瓣。"
    narrator "潮風の香りと、レモン色の光が、二人の青春を永遠に焼き付けていく。||海风的清甜与柠檬色的夕光，将属于我们两人的盛夏永远定格。"

    ## ------------------------------------------------------------------------
    ## 终章：《胶片第 37 张》
    ## ------------------------------------------------------------------------

label reader_hina_4:
    $ current_chapter = "阳菜线 Epilogue · 胶片第 37 张"
    $ reader_anchor("reader_hina_4")
    $ set_scene_meta("07.24", "汐见町 · 碧海坡道", "来年盛夏")
    scene bg slope_day with dream_fade
    play sound "audio/sfx/sfx_tram_pass.ogg"
    play music "audio/bgm/bgm_hina_theme.ogg" fadein 1.5
    show shinkai_bokeh_field

    narrator "――そして、一年後の盛夏。汐見線の電車が青い海沿いを軽快に駆ける。||——转眼间，一年后的盛夏如约而至。汐见线电车轻快地驶过蔚蓝海岸。"
    show hina happy at pos_center, sprite_breathe with dissolve
    narrator "高三になった陽菜は、お気に入りのフィルム手帖を嬉しそうに開いた。||升上高三的阳菜，正兴高采烈地翻开她最珍爱的夏日胶片手账。"
    hina "見て晴真！去年の写真、三十六枚ぜんぶ貼ったら、最後の頁だけ空いてるの！||晴真快看！把去年的三十六张照片全贴满之后，刚好只剩最后一页留白哦！"
    haruma "普通のフィルムは三十六枚撮りだからな。そこはどうするんだ？||普通的胶卷本来就是三十六张嘛。那最后一页打算留给什么？"

    show hina smile at pos_center, sprite_hop with dissolve
    narrator "陽菜は三日月みたいに目を細め、俺のカメラと繋いだ手を交互に見た。||阳菜笑得眼睛弯成月牙，交替望了望我颈间的相机和彼此紧握的双手。"

    voice "audio/voice/hina/rhina_09.ogg"
    hina "三十七枚目は、今年の夏と、これからの毎年の私たちに決まってるでしょ！||第三十七张，当然要留给今年的夏天，还有以后每一年的我们呀！"

    haruma "よし、じゃあ最初の一枚――笑って、陽菜！||好，那就拍下今年的第一张——笑一个，阳菜！"
    show hina happy at pos_center with dissolve
    hina "はーい！おーい夏、今年もよろしくねーっ！||好嘞！喂——夏天，今年也请多多指教啦——！"

    play sound "audio/sfx/sfx_camera_shutter.ogg"
    narrator "シャッター音と潮風、そして風鈴の清音が、終わらない夏へ響いていく。||快门声、海风与清脆的风铃声，一同回荡在这场永不落幕的盛夏里。"

    ## ------------------------------------------------------------------------
    ## 结局达成 & 全通解锁检测
    ## ------------------------------------------------------------------------

    $ persistent.clear_hina = True
    $ persistent.hina_cleared = True
    play sound "audio/sfx/sfx_windchime_magic.ogg"
    scene bg title_seabreeze with dream_fade

    narrator "【日向陽菜 True End『フィルムの37枚目』達成】||【日向阳菜 True End《胶片第 37 张》达成】"

    if persistent.clear_hina and persistent.clear_shiori and persistent.clear_honoka and persistent.clear_rion and not persistent.seen_true_epilogue:
        play sound "audio/sfx/sfx_windchime_magic.ogg"
        with glass_flash
        $ renpy.notify("主界面已解锁 True Epilogue《盛夏微光的彼端》！")
        narrator "四つの想いが琉璃風鈴に響き合いました――。||四份心意已在琉璃风铃中汇聚共鸣——。"
        narrator "タイトル画面にTrue Epilogueが解放されました！||主界面已解锁 True Epilogue《盛夏微光的彼端》！"

    stop music fadeout 1.5
    $ reader_finish()
    return
