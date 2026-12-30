## ============================================================================
## 《汐见风铃与盛夏微光》 — 星野凛音 个人线
## 路线标题：《带刺小猫与星海协奏曲》
## 入口标签：route_rion_start
## ============================================================================

label route_rion_start:
    $ active_route = "rion"
    $ current_chapter = "凛音线 Ch.1 · 才不是特地等你的！"
    $ reader_anchor("route_rion_start")
    $ set_scene_meta("08.21", "汐见町 · 临海木质小站", "骤雨")
    $ show_hud_ribbon = True

    stop music fadeout 1.2
    scene bg station_rain with ocean_dissolve
    play sound "audio/sfx/sfx_rain_glass.ogg"
    play music "audio/bgm/bgm_rain_hope.ogg" fadein 1.5

    narrator "昨夜、星明かりの坂道で凛音に追いついた時、彼女は俺の額にそっと触れた。||昨夜在星光坡道追上凛音时，她敏锐察觉我额头微烫，皱眉叮嘱别逞强。"
    narrator "『明日は無理しないで』と叱られた通り、連日の疲れが微熱になってしまった。||果不其然被她说中，连日赶工攒下的低烧今天发作，我只好提前离校休息。"
    narrator "夕方の通り雨に降られ、俺は人気のない汐見駅で一息ついていた。||傍晚突逢骤雨，我正坐在空无一人的汐见小站屋檐下避雨喘口气。"
    narrator "傘を畳む軽快な音とともに、見慣れた星形の銀ピンが視界に飛び込んできた。||随着清脆的收伞声，那两枚熟悉的银蓝星形发夹赫然跃入眼帘。"
    play sound "audio/sfx/sfx_footsteps_wood.ogg"
    show rion neutral at pos_center, sprite_breathe with dissolve
    rion "まったく……無理をして体調を崩すなんて、自己管理がなってないわよ！||真是的……逞强到把自己累垮发烧，你的自我管理也太差劲了吧！"
    haruma "うっ、凛音……なんでここに？||呃，凛音……你怎么会在这里？"

    show rion blush at pos_center, sprite_shy with dissolve
    narrator "凛音はぷいっと横を向きながら、温かいスープジャーと手書きノートを押し付けた。||凛音别过脸去，把还冒着热气的保温罐和工整的手写笔记塞进我怀里。"

    voice "audio/voice/rion/rrion_01.ogg"
    rion "か、勘違いしないでよね！風紀委員として帳簿を届けに来たついでなんだから！||别、别误会哦！我只是作为风纪委员顺路来送账本而已！"

    haruma "……わざわざ遠回りして、温かい生姜粥まで作ってくれたんだろ？||……其实你是特意绕了远路，还亲手熬了热乎乎的姜丝粥吧？"
    narrator "手首の青い波紐をいじる指先と、雨粒に濡れた肩。誰より不器用で優しい人だ。||她悄悄拨弄着手腕上的海浪手绳，肩头还沾着雨珠。她比谁都嘴硬心软。"

    haruma "口では面倒だって言うのに、凛音はいつも一番に俺を気にかけてくれるよな。||嘴上总嫌麻烦，可每次最先默默照顾我的人，都是凛音啊。"
    show rion surprised at pos_center, sprite_shock with dissolve
    rion "なっ……急に真面目な顔で何言ってるのよ、熱で頭がおかしくなったの！？||什、什么呀……突然一脸认真说什么胡话，烧糊涂了吗你！？"

    menu:
        "「優しくて可愛い凛音のことが、俺は大好きなんだ」||「这样笨拙又温柔的凛音，我从心底最喜欢了」":
            $ add_affection("rion", 1, "风铃轻响 · 心意微光 +1", "「一记直球告白，瞬间击穿了傲娇风纪委员的全部防线。」")
            haruma "正気だよ。俺は凛音が好きだ……俺の彼女になってくれないか。||我清醒得很。我喜欢你，凛音……愿意做我的女朋友吗？"
        "「もう強がらなくていい。一番近くで甘えてくれ」||「不用再逞强啦。以后就在我身边尽情撒娇吧」":
            $ add_affection("rion", 1, "风铃轻响 · 心意微光 +1", "「摘下带刺的贝壳，只剩下藏不住的满腔心动。」")
            haruma "好きだよ、凛音。誰にも見せない素顔も、全部俺に預けてほしい。||我喜欢你，凛音。不愿给别人看的真实模样，全部交给我吧。"

    play sound "audio/sfx/sfx_heart_warm.ogg"
    play music "audio/bgm/bgm_sunset_confession.ogg" fadein 1.2
    show rion blush at pos_center, sprite_shy with dissolve
    narrator "凛音の顔が茹でダコみたいに真っ赤になり、両手で顔を覆って硬直した。||凛音的脸蛋瞬间红得快要冒烟，双手猛地捂住脸蛋彻底宕机在原地。"

    voice "audio/voice/rion/rrion_02.ogg"
    rion "っ……ば、バカ晴真！そんな直球で言われたら、反論できないじゃない……！||唔……笨、笨蛋晴真！你这么直球告白，叫我怎么反驳啊……！"

    narrator "指の隙間から潤んだ紫の瞳がちらりと覗き、蚊の鳴くような甘い声が漏れる。||指缝间偷偷露出一双水润的星海紫眸，随即溢出如小猫哼鸣般的软糯低语。"

    voice "audio/voice/rion/rrion_03.ogg"
    rion "……わ、私だって、ずっと前からあんたのことが大好きだったんだからねっ！||……我、我也是啊，从好早以前开始，我就最喜欢你这个笨蛋了啦！"

    haruma "……うん。じゃあ今度こそ、ちゃんと俺から手を繋ぐな。||……嗯。那这一次，换我光明正大地牵起你的手吧。"
    show rion smile at pos_center with dissolve
    rion "……っ、ほんの少しだけよ？風邪、うつされても知らないんだから。||……唔，只准牵一会儿哦？传染给我感冒的话，我可不管你。"

    ## ------------------------------------------------------------------------
    ## 第 2 章：傲娇女友与不敢寄出的合奏
    ## ------------------------------------------------------------------------

label reader_rion_2:
    $ current_chapter = "凛音线 Ch.2 · 傲娇女友与不敢寄出的合奏"
    $ reader_anchor("reader_rion_2")
    $ set_scene_meta("08.23", "海风学园 · 黄昏长廊", "放学后")
    scene bg classroom_day with sunlight_fade
    play music "audio/bgm/bgm_rion_theme.ogg" fadein 1.2

    narrator "晴れて恋人になった数日後。教室では相変わらずキリッとした風紀委員の凛音だが――||正式交往几天后，教室里她依然端着一丝不苟的风纪委员架子，可一等大家离开——"
    scene bg corridor_dusk with ocean_dissolve
    play sound "audio/sfx/sfx_footsteps_wood.ogg"
    show rion blush at pos_center, sprite_shy with dissolve
    narrator "夕焼けの廊下に人影が消えた瞬間、こっそり俺の小指に自分の小指を絡めてくるのだ。||确认黄昏长廊里没人影的瞬间，她就悄悄把小指勾上了我的小指。"

    voice "audio/voice/rion/rrion_04.ogg"
    rion "ふーん……そこまで言うなら、今日だけ特別に手を繋いであげる。離さないでよね。||哼……既然你这么诚心诚意，今天就特别允许你牵手好了。不许松开哦。"

    haruma "あはは、あげた星形の新しい髪ピン、すっごく似合ってるよ凛音。||哈哈哈，我送你的新星形发夹，戴起来真的超级适合你哦，凛音。"
    show rion happy at pos_center, sprite_hop with dissolve
    rion "べ、別に毎日鏡の前で合わせてなんか……ちょっとだけ嬉しかったけど！||才、才没有每天对着镜子反复照呢……虽然是有那么一点点开心啦！"

    show hina happy at pos_left with dissolve
    hina "おっ邪魔しまーす……じゃなくて、凛音がデレデレで可愛すぎるんですけど！||打扰啦——不对，凛音脸红撒娇的样子也太可爱了吧！"
    kotoha "スクープだね！でも二人ともお似合いだよ、応援してるからねー！||特大新闻！不过你们俩真的超般配，我们全力支持哦——！"
    show rion surprised at pos_center, sprite_shock with dissolve
    rion "ひ、陽菜に琴葉まで！もう、覗き見は風紀違反なんだからねっ！||阳、阳菜连琴叶也来凑热闹！真是的，偷看可是违反风纪的哦！"
    hide hina with dissolve

    $ set_scene_meta("08.24", "海风学园 · 海景天台", "午后")
    stop music fadeout 1.0
    scene bg rooftop_day with ocean_dissolve
    play sound "audio/sfx/sfx_ocean_breeze.ogg"
    play music "audio/bgm/bgm_rain_hope.ogg" fadein 1.5

    narrator "けれど風鈴展の閉幕ミニ演奏会に向けてリコーダーで音合わせをしていた午後――||然而在为风铃展闭幕演奏会用竖笛校准音准的那个午后——"
    narrator "中学の吹奏楽部で一緒だった同級生からの連絡を見て、凛音の指先が凍りついた。||看到中学吹奏乐部旧友发来的消息时，凛音握着竖笛的指尖骤然变得冰凉。"

    show rion sad at pos_center with dissolve
    haruma "凛音……顔色が悪いぞ。何かあったのか？||凛音……你脸色不太好。发生什么事了吗？"
    narrator "凛音は金網の向こうの海を見つめ、強がるように波紐をぎゅっと握った。||凛音望着铁丝网外波光粼粼的大海，下意识攥紧了手腕上的海浪手绳。"

    voice "audio/voice/rion/rrion_05.ogg"
    rion "私ね、中学の部活で練習に厳しすぎて……冷たいって誤解されたことがあるの。||我呀，以前在中学社团排练时太过较真……曾被大家误解成冷漠难相处。"

    rion "本当は良い演奏がしたかっただけなのに。それ以来、棘で守る癖がついちゃって……。||我明明只是想奏出最棒的合奏而已。从那以后，我就习惯用带刺的话武装自己……"
    narrator "強い言葉の裏で、誰よりも傷つきやすかった小さな猫の心。||在强硬吐槽的背后，藏着的是一颗比谁都怕受伤、渴望被理解的柔软真心。"

    menu:
        "「凛音の真剣さは冷たさじゃない。一番熱い優しさだよ」||「凛音的认真从来不是冷漠，而是最炽热的温柔啊」":
            $ add_affection("rion", 1, "风铃轻响 · 心意微光 +1", "「终于有人稳稳接住了她笨拙的认真与全部真心。」")
            haruma "俺が保証する。昔の子たちにも、今の凛音の音色を聴かせてやろうぜ。||我向你保证。也请昔日的伙伴们，听一听如今凛音吹出的清澈旋律吧。"
        "「一人で行かせない。俺が隣でずっと味方をしてるから」||「别一个人去。我会一直在身旁坚定支持你」":
            $ add_affection("rion", 1, "风铃轻响 · 心意微光 +1", "「不再害怕被误解，因为身旁有了无条件偏爱她的少年。」")
            haruma "怖かったら俺の手を握ってろ。お前の奏でる音は、誰より綺麗なんだ。||要是紧张就紧握着我的手。你吹出的竖笛声，比任何乐音都要动听。"

    show rion blush at pos_center, sprite_shy with dissolve
    narrator "凛音は目尻の雫を素早く拭うと、ほっと息を吐いて俺の肩に額を預けた。||凛音飞快拭去眼角微湿，终于松了口气，把额头轻轻靠上了我的肩膀。"

    voice "audio/voice/rion/rrion_06.ogg"
    rion "……ありがと、晴真。あんたが隣にいてくれるなら、もう一度みんなの前で吹いてみる。||……谢谢你，晴真。只要有你在我身边，我愿意鼓起勇气再为大家吹奏一次。"

    narrator "翌日、俺が付き添う中で昔の部員と向き合い、長いわだかまりは笑顔で解けた。||隔天在我陪她一起去见旧友后，对方笑着道出歉意，多年的误会就此冰释。"

    $ set_scene_meta("08.25", "海风学园 · 海景天台", "晚霞")
    $ unlock_cg("cg_rion_flute")
    scene cg rion_flute with sunlight_fade
    play music "audio/bgm/bgm_rion_theme.ogg" fadein 1.2
    show shinkai_bokeh_field
    narrator "茜色の天台で、凛音は迷いのない美しい音色で本番の協奏曲を吹き始めた。||在茜色染红的天台上，凛音迎着海风，吹响了毫无迷茫的清澈协奏曲。"
    rion "どう？風鈴の音と綺麗に重なったでしょ――べ、別に褒めてほしいわけじゃないけど！||怎么样？和风铃的音色完美重合了对吧——才、才不是想听你夸我啦！"
    haruma "文句なしの満点だよ、凛音。本番が楽しみだ。||无可挑剔的满分哦，凛音。真期待正式演出的夜晚。"

    ## ------------------------------------------------------------------------
    ## 第 3 章：星海下的单人合奏
    ## ------------------------------------------------------------------------

label reader_rion_3:
    $ current_chapter = "凛音线 Ch.3 · 星海下的单人合奏"
    $ reader_anchor("reader_rion_3")
    $ set_scene_meta("08.27", "旧玻璃花房 · 盛夏琉璃风铃展", "星夜")
    scene bg conservatory_night with dream_fade
    play music "audio/bgm/bgm_festival.ogg" fadein 1.5
    play sound "audio/sfx/sfx_windchime_magic.ogg"
    show glass_shimmer_dust

    narrator "風鈴展のフィナーレ。満天の灯火と数百の琉璃風鈴の中、凛音は胸を張って舞台に立った。||风铃展压轴之夜，在璀璨灯火与数百枚琉璃风铃环绕下，凛音昂首站上了舞台。"
    narrator "澄み渡るリコーダーの独奏『星汐協奏曲』が風鈴の和音と溶け合い、会場が拍手に包まれる。||清越空灵的竖笛独奏《星汐协奏曲》与风铃和声交融，全场爆发出经久不息的掌声！"

    hina "凛音、最高だったよー！かっこよすぎて泣いちゃった！||凛音，刚才实在太棒啦！帅气得我都感动哭了！"
    honoka "風鈴と笛の音が本当に星みたいに響いてました！||风铃与竖笛交织的声音，真的就像满天星光在歌唱一样呢！"
    shiori "凛音さんの心音、今夜は少しも曇りがありませんね。||凛音今夜的心声，连一丝阴霾都没有了呢。"

    $ set_scene_meta("08.28", "汐见海湾 · 星空沙滩与白灯塔", "星夜")
    stop music fadeout 1.0
    scene bg lighthouse_dusk with dream_fade
    play music "audio/bgm/bgm_starry_promise.ogg" fadein 1.5
    play sound "audio/sfx/sfx_ocean_breeze.ogg"

    narrator "アンコールを終えた凛音が俺の手を引き、白灯台から星降る白砂浜へ駆け出した。||返场谢幕后，凛音拉起我的手，沿着白灯塔一路小跑到了星辉满溢的静谧沙滩。"
    scene bg beach_night with ocean_dissolve
    narrator "紫紺の夜空に星屑が降り注ぎ、波音が二人の鼓動を優しく包み込む。||紫绀色夜空洒满细碎星光，温柔的涛声包裹着彼此清晰的心跳。"

    $ unlock_cg("cg_rion_starlight")
    scene cg rion_starlight with dream_fade
    show shinkai_bokeh_field
    play sound "audio/sfx/sfx_windchime_magic.ogg"

    narrator "凛音は強がりも棘もぜんぶ脱ぎ捨て、星明かりの下で俺の胸にぎゅっと抱きついた。||凛音彻底卸下了所有的傲娇与防备，在璀璨星光下用力扑进我的怀里紧紧相拥。"

    voice "audio/voice/rion/rrion_07.ogg"
    rion "もう、強がるのやめた……晴真、私の手をずっと離さないでくれてありがとう！||我再也不嘴硬了……晴真，谢谢你一直这么用力地抓紧我的手！"

    haruma "当たり前だろ。お前の不器用な優しさごと、ずっと俺が守るよ。||那当然。连同你笨拙又可爱的温柔，我都会一辈子好好珍藏。"
    narrator "凛音が少し背伸びをして頬に手を添え、星海のように輝く瞳で微笑んだ。||凛音微微踮起脚尖，温热掌心轻捧我的脸颊，星海般的双眸满是柔情笑意。"

    voice "audio/voice/rion/rrion_08.ogg"
    rion "ねえ、目、閉じて……今夜は私から、あんたに大好きって伝える番だから。||呐，闭上眼睛……今晚，该换我主动告诉你我有多喜欢你了。"

    play sound "audio/sfx/sfx_heart_warm.ogg"
    narrator "そっと触れた唇は驚くほど柔らかく、夏の星屑が二人の頭上で優しく煌めいた。||轻触而来的唇瓣柔软得令人屏息，盛夏满天星屑在两人头顶温柔闪烁。"

    ## ------------------------------------------------------------------------
    ## 终章：《只对你生效的优待券》
    ## ------------------------------------------------------------------------

label reader_rion_4:
    $ current_chapter = "凛音线 Epilogue · 只对你生效的优待券"
    $ reader_anchor("reader_rion_4")
    $ set_scene_meta("07.22", "汐见町 · 碧海坡道", "来年盛夏")
    scene bg slope_day with sunlight_fade
    play sound "audio/sfx/sfx_ocean_breeze.ogg"
    play music "audio/bgm/bgm_rion_theme.ogg" fadein 1.5
    show shinkai_bokeh_field

    narrator "――そして一年後の盛夏。軽やかな鼻歌を奏でながら、凛音と潮風坂を下る。||——转眼间，一年后的盛夏到来。凛音哼着轻快旋律，与我十指相扣走过碧海坡道。"
    show rion happy at pos_center, sprite_breathe with dissolve
    narrator "お揃いの波紐が陽射しに揺れ、星形の髪ピンが青空にきらりと光った。||手腕上成对的海浪手绳随步轻晃，星形银发夹在蔚蓝晴空下闪耀着微光。"

    haruma "なあ凛音、元・風紀委員が真っ昼間から堂々と恋人繋ぎしていいのかよ？||我说凛音，风纪委员大白天这么光明正大地和人十指相扣，没关系吗？"
    show rion smile at pos_center, sprite_hop with dissolve
    narrator "からかうと、凛音は少しだけ顎を上げて得意げに、けれどとびきり甘く笑った。||听见我的调侃，凛音略微扬起下巴，露出既骄傲又甜度破表的灿烂笑容。"

    voice "audio/voice/rion/rrion_09.ogg"
    rion "他人には当然厳しいわよ？――でも、あんたにだけは一生、特別免除なんだから！||对别人当然很严格呀？——不过唯独对你，这辈子都终身豁免哦！"

    haruma "ははっ、最強の優待券をもらったな。これからもよろしく、凛音。||哈哈，那我可拿到史上最强的优待券啦。往后余生也请多指教，凛音。"
    show rion blush at pos_center, sprite_shy with dissolve
    rion "も、もうっ……こっちこそ、ずっと一緒にいなさいよね、バカ晴真！||真、真是的……我这边才要说，你一辈子都不许离开我哦，笨蛋晴真！"

    narrator "夏空に溶ける笑い声と海風が、二人の新しい協奏曲をどこまでも運んでいった。||融化在盛夏晴空里的笑声与海风，将属于两人的全新协奏曲传向遥远彼方。"

    ## ------------------------------------------------------------------------
    ## 结局达成 & 全通解锁检测
    ## ------------------------------------------------------------------------

    $ persistent.clear_rion = True
    $ persistent.rion_cleared = True
    play sound "audio/sfx/sfx_windchime_magic.ogg"
    scene bg title_seabreeze with dream_fade

    narrator "【星野凛音 True End『君だけに有効な優待券』達成】||【星野凛音 True End《只对你生效的优待券》达成】"

    if persistent.clear_hina and persistent.clear_shiori and persistent.clear_honoka and persistent.clear_rion and not persistent.seen_true_epilogue:
        play sound "audio/sfx/sfx_windchime_magic.ogg"
        with glass_flash
        $ renpy.notify("主界面已解锁 True Epilogue《盛夏微光的彼端》！")
        narrator "四つの想いが琉璃風鈴に響き合いました――。||四份心意已在琉璃风铃中汇聚共鸣——。"
        narrator "タイトル画面にTrue Epilogueが解放されました！||主界面已解锁 True Epilogue《盛夏微光的彼端》！"

    stop music fadeout 1.5
    $ reader_finish()
    return
