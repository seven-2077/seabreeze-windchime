## ============================================================================
## 《汐见风铃与盛夏微光》 — 主线第一幕：初夏结成篇（第 1–3 章）
## 严格遵守 ENGINE_CONTRACT.md：双语 ja||zh、防超框字数红线、统一资产路径
## ============================================================================

label common_ch01:
    $ current_chapter = "第1章 · 单节电车与蝉鸣初夏"
    $ reader_anchor("common_ch01")
    $ set_scene_meta("07.18", "汐见町 · 汐见线临海电车", "晴")
    $ show_hud_ribbon = True

    stop music fadeout 0.8
    scene bg tram_interior with sunlight_fade
    play sound "audio/sfx/sfx_tram_pass.ogg"
    play music "audio/bgm/bgm_morning_tram.ogg" fadein 1.2
    show shinkai_bokeh_field

    "ガタンゴトンと、一両だけの電車が海辺を走る。||咣当咣当，只有一节车厢的临海电车贴着海岸驰骋。"
    "開け放った窓から、潮の香りと蝉時雨が飛び込んでくる。||敞开的车窗外，咸涩的海风与蝉鸣如骤雨般涌进车厢。"
    "真っ白な入道雲の下、汐見の海は宝石みたいに煌めいていた。||雪白的积雨云之下，汐见町的海面像宝石般闪耀。"
    "期末テスト最終日。もうすぐ、高校二年生の夏休みが始まる。||期末考最后一天。高二的盛夏暑假，马上就要开始了。"

    haruma "ふぅ……今年の夏も、ずいぶん眩しいな。||呼……今年的夏天，也还是一样耀眼啊。"

    "首に下げた古いフィルムカメラを軽く叩いて、俺は駅で降りた。||轻轻拍了拍挂在颈间的旧胶片相机，我走下了汐见站。"

    $ set_scene_meta("07.18", "汐见町 · 碧海坡道", "晴")
    scene bg slope_day with tram_wipe
    play sound "audio/sfx/sfx_cicada_summer.ogg"
    play music "audio/bgm/bgm_hina_theme.ogg" fadein 1.0
    show shinkai_bokeh_field

    "海風学園へ続く真っ直ぐな坂道。両脇には淡い紫陽花が揺れている。||通往海风学园的笔直坡道两旁，浅蓝绣球花随风轻晃。"
    "その眩しい坂の上から、弾むような足音が駆けてきた。||就在这时，坡道上方传来了轻快活泼的奔跑脚步声。"

    show hina happy at pos_center, sprite_hop with dissolve
    voice "audio/voice/hina/c01_hina_01.ogg"
    hina "おはよう、晴真！ほら、今日の入道雲、特大バニラアイスみたい！||早安，晴真！快看快看，今天的积雨云像特大号香草冰淇淋！"

    play sound "audio/sfx/sfx_glass_clink.ogg"
    "ひんやり冷たいラムネ瓶が、俺の頬にぴたりと押し当てられる。||冰凉沁心的波子汽水瓶，冷不丁贴上了我的脸颊。"

    haruma "うわっ、冷たっ！陽菜、朝から奇襲はやめろって。||哇，好冰！阳菜，大清早别搞突袭啊。"

    show hina smile at pos_center with dissolve
    voice "audio/voice/hina/c01_hina_02.ogg"
    hina "えへへ、寝ぼけ顔だったからさ！テスト終わったら海行こっ！||嘿嘿，谁让你一脸没睡醒！考完试咱们去海边吧！"

    "隣家に住む幼馴染の日向陽菜は、まるで太陽を擬人化したみたいだ。||住在隔壁的青梅日向阳菜，简直像把盛夏太阳穿在了身上。"
    "揺れる向日葵の髪飾りと、カバンについたレモン色のガラス玉。||耳畔摇晃的向日葵发饰，和挂在挎包上的柠檬色玻璃珠。"

    takumi "おいおい、朝からイチャつくなよ幼馴染コンビ。||喂喂，大清早别秀恩爱啊，青梅竹马二人组。"

    show hina blush at pos_center, sprite_shy with dissolve
    hina "ち、違うってば拓海！ただの朝ラムネ配給だし！||才、才不是呢拓海！这只是早安波子汽水配给而已！"

    haruma "配給って言い方はどうなんだ。おはよう、拓海。||用配给来形容也太怪了吧。早安，拓海。"

    takumi "俺の分は？……ない？知ってた。世知辛い夏だぜ。||我的份呢？……没有？早料到了。世态炎凉的夏天啊。"

    show hina happy at pos_center, sprite_hop with dissolve
    hina "ほらほら、遅刻したら星野さんに怒られるよ！ダッシュだー！||快走快走，迟到了又要被星野同学念叨啦！冲刺咯！"

    hide hina with dissolve

    $ set_scene_meta("07.18", "私立海风学园 · 教室", "晴")
    scene bg classroom_day with ocean_dissolve
    play music "audio/bgm/bgm_classroom_noon.ogg" fadein 0.8

    "なんとかチャイムぎりぎりで教室に滑り込み、俺は息を整えた。||好不容易踩着铃声滑进教室，我长长喘了口气。"
    "海風で揺れる白いカーテンの向こうから、凛とした声が降ってくる。||被海风吹起的白纱窗帘旁，一道清亮利落的声音落了下来。"

    play music "audio/bgm/bgm_rion_theme.ogg" fadein 0.8
    show rion neutral at pos_center with dissolve
    voice "audio/voice/rion/c01_rion_01.ogg"
    rion "ちょっと夏川！またシャツの襟元が曲がってるじゃない！||喂，夏川！你的衬衫领口怎么又歪掉了！"

    haruma "えっ、本当だ。走ってきたせいか……って、星野、近っ。||咦，真的诶。大概是刚才跑太急……喂，星野，太近了。"

    "クラスの風紀委員・星野凛音は、眉を寄せながら俺の襟を直してくれる。||班上的风纪委员星野凛音，一边微微皱眉一边帮我整理领口。"
    "星のヘアピンが陽光を弾いて、近くで見るとやけに綺麗だった。||星形发夹映着窗外阳光，凑近看时莫名有些晃眼。"

    show rion blush at pos_center, sprite_shock with dissolve
    voice "audio/voice/rion/c01_rion_02.ogg"
    rion "か、勘違いしないでよね！風紀委員として見過ごせないだけなんだから！||别、别误会！我只是身为风纪委员看不惯而已，才没一直看你！"

    takumi "出たな、星野さんの伝家の宝刀『勘違いしないでよね』。||出现了，星野同学的传家宝刀“别误会”。"

    show rion surprised at pos_center, sprite_hop with dissolve
    rion "藤堂まで余計なことを言わない！ほら、席につきなさい！||藤堂你也别多嘴！好了，快回座位准备考试！"

    kotoha "ふふっ、朝から良いネタ見ちゃった♪ テスト頑張ろうね、みんな！||呵呵，一早就看到好素材啦♪ 大家期末考加油哦！"

    "新聞部の橘琴葉がメモ帳を揺らしながら笑うと、教室がどっと沸いた。||新闻部的橘琴叶晃着小笔记本笑起来，教室里顿时热闹一片。"

    hide rion with dissolve

    $ set_scene_meta("07.18", "私立海风学园 · 放学长廊", "黄昏")
    scene bg corridor_dusk with ocean_dissolve
    play sound "audio/sfx/sfx_cicada_summer.ogg"
    play music "audio/bgm/bgm_classroom_noon.ogg" fadein 0.8

    "最終科目のベルが鳴り響き、長い試験期間がついに終わった。||最后一科的下课铃响起，漫长的考试周终于落下帷幕。"
    "西日が差し込む校舎の廊下を抜け、俺は海風が香る中庭へと足を運ぶ。||穿过洒满斜阳的学园木质长廊，我迎着咸湿海风走出了教学楼。"

    $ set_scene_meta("07.18", "私立海风学园 · 花圃旁", "晴")
    scene bg flower_terrace_day with sunlight_fade
    play music "audio/bgm/bgm_honoka_theme.ogg" fadein 1.0
    show summer_petals_drift

    "花壇の横を歩いていると、優しい花の香りと小さな声がした。||路过阶梯花圃旁时，一阵清甜花香与轻软嗓音拂过耳畔。"

    show honoka smile at pos_center, sprite_breathe with dissolve
    voice "audio/voice/honoka/c01_honoka_01.ogg"
    honoka "あ、夏川先輩！試験お疲れさまです。よかったら、冷たいタオルをどうぞ。||啊，夏川前辈！考试辛苦啦。不介意的话，请用这条冰湿巾。"

    "一年生の浅羽穂花が、頬に淡いえくぼを浮かべてタオルを差し出す。||一年级学妹浅羽穗花颊边浮现淡淡梨涡，双手递来冰凉湿巾。"
    "胸元では白いレースのリボンと、桜を封じた押し花のしおりが揺れていた。||领口的白蕾丝蝴蝶结，和封存樱花的透明押花书签微微摇曳。"

    haruma "ありがとう、浅羽さん。……あ、また可愛い花を摘んだんだな。||谢谢你，浅羽同学。……啊，今天又采到漂亮野花了啊。"

    show honoka blush at pos_center, sprite_shy with dissolve
    honoka "はい……岬のガラス温室の周りに、夏のお花がたくさん咲いていて。||嗯……海角旧玻璃花房周围，盛夏的野花开得可好看了。"
    honoka "先輩も、あとで温室に行かれますか？||前辈一会儿也要去旧玻璃花房吗？"

    haruma "ああ。祖父のガラス工具箱を引き取りに行こうと思って。||嗯，我打算去把外公留下的玻璃工具箱整理一下。"

    show honoka happy at pos_center, sprite_hop with dissolve
    honoka "じゃあ、あとでお会いできたら嬉しいです！楽しみにしてますね。||那待会儿要是能遇见就太好啦！我会期待着的哦。"

    "ぺこりと可愛くお辞儀をして、穂花は藤のカゴを抱えて去っていった。||乖巧地微微鞠躬后，穗花拎着小藤编篮轻快地离开了。"

    hide honoka with dissolve

    $ set_scene_meta("07.18", "海角山丘 · 旧玻璃花房", "黄昏")
    scene bg conservatory_dusk with ocean_dissolve
    play sound "audio/sfx/sfx_door_chime.ogg"
    play music "audio/bgm/bgm_shiori_theme.ogg" fadein 1.2
    show glass_shimmer_dust

    "西日が海をオレンジ色に染める頃、俺は海角の旧玻璃花房を訪れた。||夕阳将海面染成橘金色时，我推开了海角旧玻璃花房的木门。"
    play sound "audio/sfx/sfx_footsteps_wood.ogg"
    "ギシッと懐かしい木の床を踏みしめると、頭上で無数のガラスが揺れた。||踩在泛着旧木香的地板上，头顶悬挂的数百枚手工琉璃风铃轻轻摇曳。"
    "差し込む夕陽がプリズムみたいに砕け、床に七色の光を落としていた。||斜照的晚霞碎成万千棱光，在木地板上铺满星屑般的光斑。"

    "作業台に残った祖父の工具箱を開けると、底から古い図書カードが滑り落ちた。||随手打开工作台上外公的旧工具箱，底层悄然滑落出一张泛黄的借书卡。"
    play sound "audio/sfx/sfx_page_turn.ogg"
    haruma "『海風学園・汐見書閣』……じいちゃん『夏川凪』の名前があるぞ？||「海风学园·汐见书阁」……上面居然有外公「夏川凪」的签名？"
    "すぐ下の行に並ぶ『白露澄』の美しい字を眺め、俺はそっと手帳へ挟んだ。||紧挨下面的另一行娟秀字迹「白露澄」被夕阳晃淡，我顺手夹进了手账。"

    play sound "audio/sfx/sfx_windchime_soft.ogg"
    "チリン、と澄んだ音色。光の中に、銀青色の長い髪が揺れていた。||叮铃——清脆铃音拂过，七彩光影里立着一道银蓝长发的身影。"

    show shiori neutral at pos_center, sprite_breathe with dissolve
    "真っ白な猫を足元に従えたその少女は、ゆっくりと俺を振り返った。||脚边蹲着一只白猫的少女，闻声缓缓转过头来望向我。"

    ramune "にゃあ。||喵呜。"

    voice "audio/voice/shiori/c01_shiori_01.ogg"
    shiori "……あなたは、ここのガラスを直していた職人さんのお孫さん？||……你是以前在这里修补玻璃的老匠人的外孙吗？"

    haruma "えっと、夏川晴真です。君は……二組の隣に転校してきた白露さん？||那个，我是夏川晴真。你是……隔壁班的转学生白露同学？"

    show shiori smile at pos_center with dissolve
    shiori "白露栞です。……その子、ラムネが珍しく懐いていますね。||我是白露栞。……这孩子叫波子，真难得它愿意亲近陌生人。"

    "白猫のラムネが、喉を鳴らしながら俺のスニーカーにすり寄ってくる。||白猫波子呼噜呼噜地蹭着我的运动鞋，还歪头瞅了我一眼。"
    "その瞬間、風もない温室の奥で、一つの古びた風鈴が微かに震えた。||就在那一刻，毫无风声的花房深处，一枚古老风铃轻颤着响了。"

    play sound "audio/sfx/sfx_windchime_magic.ogg"
    show shiori surprised at pos_center with dissolve
    voice "audio/voice/shiori/c01_shiori_02.ogg"
    shiori "……聞こえましたか？風もないのに、古い風鈴が鳴りました。||……你听见了吗？明明没有风，这枚古风铃却自己响了。"

    haruma "うそだろ……窓も閉まってるのに、光まで揺れてる……？||不会吧……窗户明明都关着，玻璃里怎么还泛着微光……？"

    sosuke "おや、晴真に栞ちゃん。……どうやら『心響』が目を覚ましたようだね。||哦呀，晴真和小栞。……看来“心响”终于苏醒了呢。"

    "麦わら帽子をかぶった元駅長の海原宗介さんが、苦笑いを浮かべて現れた。||戴着草帽的退休老站长海原宗介，带着温和却略带忧色的笑容走来。"

    sosuke "実はな、晴真。この旧玻璃花房、八月の終わりに取り壊される予定なんだ。||其实啊晴真，这座旧玻璃花房，原定今年八月底就要拆除了。"

    haruma "えっ！？じいちゃんが建てた、この花房が取り壊しに……！？||什么！？外公亲手修建的这座玻璃花房，要被拆掉……！？"

    show shiori neutral at pos_center with dissolve
    shiori "……ここがなくなったら、古い風鈴たちの想いも消えてしまいます。||……如果这里消失了，古风铃封存的心意也会随海风消散的。"

    sosuke "まだ諦めるのは早いぞ。明日、みんなを呼んでくれないか？||现在放弃还太早啦。明天能把你的朋友们都叫来吗？"
    sosuke "町役場から、花房を守るための『条件』をもらってきたんだ。||我刚刚从镇公所那边，谈下来一个能守住花房的“约定”。"

    "夕暮れのプリズム光の中で、俺の胸に静かな決意が灯った。||在晚霞折射的七彩棱光里，我心底悄然燃起了一股热意。"

    jump common_ch02


## ============================================================================
## 第 2 章：玻璃花房复兴委员会！
## ============================================================================

label common_ch02:
    $ current_chapter = "第2章 · 玻璃花房复兴委员会！"
    $ reader_anchor("common_ch02")
    $ set_scene_meta("07.19", "海角山丘 · 旧玻璃花房", "晴")

    scene bg conservatory_day with sunlight_fade
    play music "audio/bgm/bgm_conservatory.ogg" fadein 1.0
    show shinkai_bokeh_field

    "翌日。俺の連絡を聞いた面々が、早朝からガラス花房に勢揃いした。||第二天一大早，接到我消息的伙伴们齐刷刷聚在了旧玻璃花房。"

    sosuke "よく集まってくれたね。町役場の条件は、とてもシンプルだよ。||谢谢大家赶过来。镇公所开出的条件其实非常明确。"
    sosuke "八月末までに、町に散らばった四つの『失声の古風鈴』を見つけて直すこと。||在八月底前，寻回并修复散落在镇上的四枚“失声古风铃”。"
    sosuke "そして『真夏の琉璃風鈴展』を成功させれば、花房は永久保存される。||只要“盛夏琉璃风铃展”能打动小镇居民，花房就能永久保留。"

    show hina happy at pos_center, sprite_hop with dissolve
    hina "よしっ！決まりだね！今この瞬間『ガラス花房復興委員会』発足ーっ！||好耶！就这么定了！此刻起“玻璃花房复兴委员会”正式成立！"

    show rion neutral at pos_right with dissolve
    rion "ちょっと日向、勢いだけで決めないの。予算も日程も……||喂日向，别光靠一股劲拍板啊。预算和日程都还没——"

    show hina smile at pos_left with dissolve
    hina "凛音ちゃんがいてくれたら無敵だよ！ねっ、晴真！||只要有凛音酱在就无敌啦！对吧，晴真！"

    haruma "ああ、俺もじいちゃんの花房は絶対残したい。みんな、力を貸してくれ。||嗯，我也无论如何都想守住外公的花房。拜托大家帮我一把。"

    kotoha "面白そう！新聞部としても全面取材＆応援するよ！||听起来超棒！我们新闻部也会全力采访和应援的！"

    takumi "俺は力仕事と冷やし麦茶の消費係を拝命しようじゃないか！||那我就光荣接下力气活和冰麦茶消灭专员的重任吧！"

    hide hina with dissolve
    hide rion with dissolve

    play music "audio/bgm/bgm_comedy.ogg" fadein 0.8
    "まずは埃まみれのガラス花房を蘇らせる、全員大掃除からスタートだ！||第一步，就从让蒙尘已久的玻璃花房重获新生的全员大扫除开始！"

    show hina happy at pos_center with dissolve
    hina "高いところのガラスは任せて！うーんと、あと少しで届くのに……！||高处的玻璃交给我吧！嗯——再踮一点点就够到了……！"

    haruma "おい陽菜、脚立の上で背伸びすんなって！危ないぞ！||喂阳菜，别在梯子上乱踮脚啊！很危险的！"

    show hina surprised at pos_center, sprite_shock with dissolve
    hina "わわっ！？足が滑ったぁーっ！！||哇哇！？脚打滑了啊啊啊！！"

    "俺は慌てて駆け寄り、落ちてきた陽菜を両腕でしっかり受け止めた。||我箭步冲过去，伸出双臂稳稳把跌下来的阳菜接进了怀里。"

    show hina blush at pos_center, sprite_shy with dissolve
    voice "audio/voice/hina/c02_hina_01.ogg"
    hina "あ、あれ……晴真、今っていわゆるお姫様抱っこ……！？あうぅ、降ろして！||诶、诶……晴真，现在这岂不是所谓的公主抱……！？呜快放我下来！"

    haruma "お前が無茶するからだろ！ほら、怪我はしてないな？||还不是你乱来！好啦，没扭到脚吧？"

    hide hina with dissolve
    show rion neutral at pos_right with dissolve
    voice "audio/voice/rion/c02_rion_01.ogg"
    rion "もぉ、どいつもこいつも無計画なんだから！ほら、工程表と予算案よ！||真是的，一个个全都毫无计划！拿去，进度甘特图和预算表！"

    haruma "うわ、色分けまで完璧だ……星野、いつ作ったんだこれ！？||哇，连配色分区都这么完美……星野，你什么时候熬夜画的！？"

    show rion blush at pos_right, sprite_shy with dissolve
    rion "べ、別に夜更かししたわけじゃ……ただ気になってまとめただけよ！||才、才没有特意熬夜呢……只是顺手整理了一下而已！"

    show honoka smile at pos_left with dissolve
    voice "audio/voice/honoka/c02_honoka_01.ogg"
    honoka "みなさんお疲れさまです！冷たい苺パンナコッタを作って――きゃっ！？||大家辛苦啦！我做了冰镇草莓奶冻带来——呀啊！？"

    "バケツにつまずいた穂花の肩とトレイを、俺は間一髪で支えきった。||穗花不小心被水桶绊了一下，我险之又险地护住她的肩膀和托盘。"

    show honoka blush at pos_left, sprite_shy with dissolve
    honoka "ふぇ……ありがとうございます、先輩！パンナコッタも無事です……！||呼哇……谢谢前辈！还好草莓奶冻都安然无恙……！"

    haruma "よかった。無理して運ばなくていいから、次からは俺を呼んでくれ。||太好了。别勉强自己端这么重，下次直接叫我就行。"

    show shiori neutral at pos_center with dissolve
    "その賑やかな光景を眺めながら、栞がぽつりと真面目な顔で呟いた。||看着这副鸡飞狗跳的热闹场面，白露栞一本正经地轻声开口。"

    voice "audio/voice/shiori/c02_shiori_01.ogg"
    shiori "……人間って、集まると台風より賑やかなんですね。||……原来人类凑在一起的时候，比台风还要热闹呢。"

    "一瞬の静寂のあと、花房中にみんなの爆笑が響き渡った。||短短一秒寂静之后，整座玻璃花房里爆发出大家畅快的笑声。"

    show shiori blush at pos_center, sprite_shy with dissolve
    shiori "あ……わ、私、なにか変なことを言いましたか？||啊……我、我刚才说了什么奇怪的话吗？"

    hide honoka with dissolve
    hide rion with dissolve
    hide shiori with dissolve

    $ set_scene_meta("07.19", "海角山丘 · 旧玻璃花房", "黄昏")
    scene bg conservatory_dusk with ocean_dissolve
    play music "audio/bgm/bgm_conservatory.ogg" fadein 1.0

    "大掃除の仕上げに、俺はひび割れた試音用の古風鈴を作業台に置いた。||大扫除收尾时，我将一枚带有细微裂痕的试音古风铃摆上了工作台。"
    "祖父直伝の冷作研磨と金継ぎ風レジンで、割れ目を丁寧に繋いでいく。||用外公传授的冷作打磨与金缮风树脂，一点一点细心粘合裂纹。"

    show shiori neutral at pos_center with dissolve
    shiori "すごい……夏川くんの手つき、本当に職人さんみたいですね。||好厉害……夏川同学的手势，真的就像老玻璃匠人一样呢。"

    haruma "昔、じいちゃんの隣でずっと見てたからな。よし……これで完了だ。||小时候总蹲在外公旁边偷师嘛。好啦……这样就修好了。"

    "栞がそっと受け取り、アーチの下のフックに風鈴を掛けたその瞬間――||栞小心翼翼接过古风铃，将它轻轻挂上拱顶挂钩的那一瞬间——"

    play sound "audio/sfx/sfx_windchime_magic.ogg"
    scene cg common_opening with glass_flash
    $ unlock_cg("cg_common_opening")
    show glass_shimmer_dust

    "――チリィン……！！||——叮铃……！！"
    "窓は閉まっているのに、澄み切った音色が夕暮れの花房に響き渡った。||明明门窗紧闭毫无海风，澄澈颤音却在晚霞浸染的花房中荡漾开来。"
    "琉璃の欠片から溢れた金青の微光が、みんなの笑顔を優しく照らし出す。||琉璃深处溢出的金蓝色盛夏微光，温柔地照亮了每一张惊叹的笑脸。"

    hina "わぁっ……！今の光、ほんとに魔法みたいだよ晴真！！||哇啊……！刚才的光芒，真的就像魔法一样诶晴真！！"
    honoka "なんて優しい音なんでしょう……胸がぽかぽかします。||多么温柔的声音呀……听得心口暖烘烘的。"
    rion "ふ、風もないのに鳴るなんて非科学的だけど……綺麗、ね。||虽、虽然无风自鸣很不科学……但真的好美啊。"
    shiori "これが『心響』。みんなの優しい想いが、風鈴に届いたんです。||这就是“心响”。大家温柔的心意，确实传达到风铃里了。"

    scene bg conservatory_dusk with ocean_dissolve
    "感動の余韻の中、そろそろ片付けの仕上げをする時間になった。||在感动的余韵中，也差不多该把花房最后一点扫尾活收完了。"
    "誰の作業を手伝って一緒に片付けようか？||最后这点整理工作，要主动帮谁搭把手呢？"

    menu:
        "陽菜と窓際の整理を手伝う||帮阳菜一起整理窗边杂物":
            $ add_affection("hina", 1, "风铃轻响 · 日向阳菜 +1", "夕阳映亮了她笑弯的眼角与向日葵发饰。")
            show hina happy at pos_center, sprite_hop with dissolve
            hina "やった！晴真が来てくれると百倍はかどるんだよなー！||太好啦！只要晴真来帮忙，干活效率就能翻一百倍呢！"
            "二人で埃を払い合ううち、夕陽に照らされた陽菜の笑顔がぐっと近づいた。||两人一边拍去彼此袖口的灰尘，夕阳里阳菜明媚的笑脸悄然凑近。"
            show hina blush at pos_center, sprite_shy with dissolve
            hina "……ねえ晴真。さっきのお姫様抱っこ、実はちょっとドキッとしたよ。||……呐晴真，刚才那个公主抱，其实我心跳漏了一拍哦。"
            haruma "お、おう……次からはちゃんと足元見てくれよな。||哦、哦……下次你可得看准脚下啊。"
            hide hina with dissolve

        "栞と風鈴の調音を手伝う||陪栞一起校准古风铃音色":
            $ add_affection("shiori", 1, "风铃轻响 · 白露栞 +1", "琉璃风铃在两人指尖之间泛起柔和微光。")
            show shiori smile at pos_center with dissolve
            shiori "ありがとう、夏川くん。……あなたの隣だと、風鈴の音が澄みますね。||谢谢你，夏川同学。……在你身边时，风铃的声音格外清澈呢。"
            "並べた風鈴をそっと鳴らすたび、栞の銀青の髪がふわりと揺れる。||每当轻轻拨响排成一列的风铃，栞银蓝色的发丝便随之轻扬。"
            show shiori blush at pos_center, sprite_shy with dissolve
            shiori "あの……夏川くんの手、すごく温かいんですね。||那个……夏川同学的手，原来这么温暖啊。"
            haruma "また指が冷えたら、いつでも工具ごと温めてやるよ。||以后手再凉了，随时来烤烤这边的暖灯吧。"
            hide shiori with dissolve

        "穂花と食器の片付けを手伝う||帮穗花一起收拾甜品餐具":
            $ add_affection("honoka", 1, "风铃轻响 · 浅羽穗花 +1", "她甜甜弯起梨涡，指尖轻触白桃蝴蝶结。")
            show honoka happy at pos_center, sprite_hop with dissolve
            honoka "わぁ、ありがとうございます先輩！二人ならすぐ終わりますね♪||哇，谢谢前辈！两个人一起的话很快就能洗完呢♪"
            "苺パンナコッタの甘い香りが残る洗い場で、穂花が小さく照れ笑いする。||飘着草莓奶冻甜香的水池边，穗花有些不好意思地弯起了眉眼。"
            show honoka blush at pos_center, sprite_shy with dissolve
            honoka "あの、お味はどうでしたか？先輩に一番最初に食べてもらいたくて……||那个，味道合口味吗？我最想让前辈第一个尝尝看的……"
            haruma "最高に美味かったよ。また作ってくれたら嬉しいな。||好吃到没话说。以后如果还能吃到就太开心了。"
            hide honoka with dissolve

        "凛音と予算表の確認を手伝う||陪凛音一起核对预算进度表":
            $ add_affection("rion", 1, "风铃轻响 · 星野凛音 +1", "她悄悄别过脸，耳尖染上一抹淡淡绯红。")
            show rion surprised at pos_center, sprite_shy with dissolve
            rion "へっ、あなたが書類仕事を手伝うなんて雪でも降るんじゃない？||咦，你居然主动帮忙核对表格，明天太阳要从西边出来啦？"
            "減らず口を叩きながらも、凛音は手慣れた様子でノートを広げてくれた。||虽然嘴上不饶人，凛音还是熟练地把整洁的笔记本摊到我面前。"
            show rion blush at pos_center with dissolve
            rion "……ま、まあ、あなたが隣で電卓叩いてくれると助かるけど。||……好、好吧，有你在旁边帮忙按计算器，确实省心不少。"
            haruma "だろ？これからも頼りにしてるぞ、頼れる会計兼委員長。||对吧？往后也拜托你啦，最靠谱的会计兼委员长。"
            hide rion with dissolve

    jump common_ch03


## ============================================================================
## 第 3 章：第一声清越的回响
## ============================================================================

label common_ch03:
    $ current_chapter = "第3章 · 第一声清越的回响"
    $ reader_anchor("common_ch03")
    $ set_scene_meta("07.20", "私立海风学园 · 海景天台", "晴")

    scene bg rooftop_day with sunlight_fade
    play music "audio/bgm/bgm_classroom_noon.ogg" fadein 1.0
    play sound "audio/sfx/sfx_ocean_breeze.ogg"
    show shinkai_bokeh_field

    "終業式の昼休み。見晴らし抜群の屋上に、委員会メンバーが集まった。||结业式这天午休，复兴委员会全员聚在了视野绝佳的学园天台。"
    "フェンスの向こうには青い海と、一両だけの汐見線電車が小さく見える。||铁丝网外是一望无际的晴海，单节汐见线电车正缓缓掠过海堤。"
    "潮風が制服のシャツを膨らませ、白い入道雲がゆっくり空を渡っていく。||咸湿海风吹鼓了夏装衬衫，蓬松的积雨云正缓缓飘过钴蓝晴空。"

    show honoka smile at pos_left with dissolve
    honoka "みなさん、冷たい麦茶とレモン水を持ってきましたよ。どうぞ♪||大家，我带了冰麦茶和柠檬水过来，请慢用哦♪"

    show hina happy at pos_right, sprite_hop with dissolve
    hina "やったー！穂花ちゃん、女神さまだよ！いっただきまーす！||好耶！穗花酱简直是盛夏女神！我开动啦！"

    show shiori neutral at pos_center with dissolve
    shiori "……ありがとうございます、浅羽さん。屋上は、風がよく通りますね。||……谢谢你，浅羽同学。天台上的海风，吹起来真舒服呢。"

    kotoha "じゃじゃーん！新聞部の取材網で、古風鈴の手がかりを掴んだよ！||当当当当！靠新闻部的情报网，我打听到古风铃的线索啦！"
    kotoha "一つ目は潮風商店街の老舗かき氷屋。二つ目は花房の海辺花壇！||第一枚在潮风商店街的老刨冰店，第二枚在花房旁的阶梯花圃！"
    kotoha "三つ目は湾の奥の白灯台。四つ目は……まだ謎の『星汐の主鈴』だって。||第三枚在海湾尽头的白灯塔。第四枚则是……至今成谜的“星汐主铃”。"

    takumi "おおっ、まるで夏休み限定ＲＰＧのクエストみたいだな！||哦哦，听起来简直像暑假限定 RPG 的主线寻宝任务啊！"
    takumi "よし、俺は商店街で『かき氷で頭がキーンとしない魔法』を探すぜ！||好，那我就在商店街寻找“吃刨冰不会冻到脑仁疼的魔法”吧！"

    hide shiori with dissolve
    hide honoka with dissolve
    show rion neutral at pos_center with dissolve
    rion "そんな魔法はないわよ藤堂。まずは一つずつ確実に回収するわ。||世上哪有那种魔法啊藤堂。咱们先脚踏实地一枚一枚找回来。"
    rion "夏川、ガラス修復の道具と接着剤は足りてるの？必要なら今日リスト出して。||夏川，玻璃修复工具和树脂胶够用吗？缺什么今天把清单报给我。"

    haruma "おお、頼もしいな会計長。一応じいちゃんの道具箱に一式揃ってるよ。||哦哦，真靠谱啊会计大人。外公的工具箱里基本一应俱全。"

    show hina happy at pos_right, sprite_hop with dissolve
    hina "よーし、明日から夏休み！みんなで最高に楽しい夏にしようね！||好耶，明天就正式放暑假啦！一起创造最棒的盛夏回忆吧！"

    hide hina with dissolve
    hide rion with dissolve

    $ set_scene_meta("07.20", "海角山丘 · 旧玻璃花房", "晴")
    scene bg conservatory_day with tram_wipe
    play music "audio/bgm/bgm_conservatory.ogg" fadein 1.0
    show summer_petals_drift

    "放課後、再び集まった花房では、昨日直した試音鈴の最終調整が始まった。||放学后回到花房，我们开始对昨天修补好的试音古铃做最后调音。"
    "細目のヤスリで縁を滑らかに磨くうち、白猫のラムネが作業台へ飛び乗る。||正用细砂纸打磨琉璃边缘时，白猫波子轻巧地一跃跳上了工作台。"

    ramune "にゃあ、ごろごろ……||喵呜，呼噜呼噜……"

    haruma "こらラムネ、ガラス粉がつくぞ。ほら、あっちのクッションで寝てろ。||喂波子，待会儿沾上玻璃粉啦。乖，去那边软垫上打盹吧。"

    show shiori smile at pos_right with dissolve
    shiori "ふふ……ラムネ、夏川くんのヤスリの音が子守唄みたいに好きみたいです。||呵呵……波子好像把夏川同学打磨玻璃的沙沙声当成摇篮曲了呢。"

    ramune "にゃっ！||喵！"
    "足元に置いたのは、角の擦り切れた酒紅色の古い本のしおり紐だった。||波子从嘴里轻轻放在桌边的，竟是一小段褪色的酒红色精装书书签带。"
    shiori "不思議ですね……この子、夕方になると学校の旧校舎側へ走るんです。||真奇怪呢……这孩子一到傍晚，就总爱叼着旧纸带往学园旧校舍那边跑。"

    "ちょうどその時、穂花が藤のカゴから透明な短冊をそっと取り出した。||就在这时，穗花从藤篮里捧出一叠晶莹剔透的手工押花短册。"

    show honoka smile at pos_center with dissolve
    voice "audio/voice/honoka/c03_honoka_01.ogg"
    honoka "先輩、昨日の風鈴に結ぶ短冊を作りました。海辺のお花入りです♪||前辈，我做了挂在昨天那枚风铃上的短册，封进了海边野花哦♪"

    "薄い透明フィルムに閉じ込められた淡い花びらが、陽光を浴びて透き通る。||封在透明薄片里的淡粉花瓣迎着日光，美得像凝固的初夏微风。"

    haruma "うわ、すごく綺麗だ。これなら風鈴の音まで優しく聞こえそうだな。||哇，太精致了。挂上这个，感觉连风铃声都会变得更温柔呢。"

    show shiori smile at pos_right with dissolve
    shiori "……本当ですね。お花と琉璃が、とても仲良く揺れています。||……真的呢。花瓣与琉璃，正非常亲密地一同摇曳着。"

    play sound "audio/sfx/sfx_windchime_soft.ogg"
    "短冊を結んで吊るすと、海風が吹き抜け、一際澄んだ音色が花房を満たした。||系好短册挂上拱顶，恰逢一阵海风穿堂而过，清越铃声瞬间满室生辉。"

    sosuke "みんな、覚えておいてくれ。『心響』には三つの鉄則がある。||大家要记住哦，“心响”有三条铁律。"
    sosuke "一つ、真摯な想いと聴き手が揃えば、風鈴は無風でも鳴り光を放つ。||第一，当真挚的心意遇上愿倾听之人，风铃就会无风自鸣并绽放微光。"
    sosuke "二つ、氷裂を直して心の結び目をほどけば、失声の鈴も蘇る。||第二，修补玻璃冰裂并解开往昔心结，失声古铃就能重获清音。"
    sosuke "三つ、この奇跡が輝くのは、真夏の海風が吹く八月末までだ。||第三，这份微光奇迹只会在盛夏海风吹拂的八月底前闪耀。"
    sosuke "そういえば三十年前、旧書閣に失くした五枚目の鈴もあったんだがね。||说起来三十年前，其实还有失落在旧书阁里的第五枚古铃呢。"
    sosuke "本に挟む薄い『秋桜の栞鈴』さ。あれだけは秋風と本の匂いが好きでね。||那是夹在书页里的扁平「秋樱书签铃」，唯独它最爱秋风和旧书香呀。"

    haruma "誰かを傷つける呪いじゃなくて、大切な夏の記憶を守る力なんだな。||不是什么伤人的诅咒，而是守护珍贵夏日记忆的温柔力量啊。"

    sosuke "その通りさ。頼んだぞ、復興委員会のみんな。||正是如此。剩下的，就交给复兴委员会的各位啦。"

    hide honoka with dissolve
    hide shiori with dissolve

    $ set_scene_meta("07.20", "汐见町 · 碧海坡道", "黄昏")
    scene bg slope_dusk with petal_dissolve
    play music "audio/bgm/bgm_dusk_tender.ogg" fadein 1.2

    "帰り道。茜色の海を見下ろす坂道で、俺たちは自然と足を止めた。||回程路上，俯瞰着茜色海面的坡道旁，大家不约而同放慢了脚步。"
    "長い影が白いガードレールに伸び、遠くから踏切のカンカンという音が響く。||拉长的身影斜映在白色护栏上，远处传来平交道口清脆的叮当铃声。"

    kotoha "ほらほら、みんな寄ってー！晴真、フィルムカメラの出番だよ！||来来来，大家靠拢一点！晴真，该你的胶片相机大显身手啦！"

    show hina happy at pos_left, sprite_hop with dissolve
    voice "audio/voice/hina/c03_hina_01.ogg"
    hina "ねえ晴真、記念の一枚目撮ってよ！復興委員会、始動の夏だーっ！||呐晴真，快帮我们拍第一张纪念照！复兴委员会起航之夏！"

    show shiori smile at pos_center with dissolve
    voice "audio/voice/shiori/c03_shiori_01.ogg"
    shiori "……不思議ですね。誰かと歩く帰り道って、こんなに暖かいんですね。||……真不可思议。和大家一起走回家的路，原来这么温暖啊。"

    show rion blush at pos_right, sprite_shy with dissolve
    voice "audio/voice/rion/c03_rion_01.ogg"
    rion "ほら、ぼーっとしてないでシャッター押しなさいよ。……私も笑うから。||喂，别发呆了快按快门呀。……我、我也会好好笑一下的。"

    takumi "おい夏川、俺のイケメン角度もちゃんとフレームに入れろよな！||喂夏川，可别忘了把我最帅的侧脸角度也框进取景器里啊！"

    haruma "はいはい、了解。よし、みんな笑って！はい、チーズ！||好好好，收到。来，大家看镜头笑一个！三、二、一，茄子！"

    play sound "audio/sfx/sfx_camera_shutter.ogg"
    "カシャッ、という軽やかなシャッター音とともに、俺たちの盛夏が幕を開けた。||伴随清脆的快门轻响，属于我们的盛夏故事正式拉开了大幕。"

    hide hina with dissolve
    hide shiori with dissolve
    hide rion with dissolve

    jump common_ch04
