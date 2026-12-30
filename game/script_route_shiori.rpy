## ============================================================================
## 《汐见风铃与盛夏微光》 — 白露栞 个人线
## 路线标题：《听见微光的守铃人》
## 入口标签：route_shiori_start
## ============================================================================

label route_shiori_start:
    $ active_route = "shiori"
    $ current_chapter = "栞线 Ch.1 · 半步距离的消融"
    $ reader_anchor("route_shiori_start")
    $ set_scene_meta("08.21", "海角山丘 · 旧玻璃花房", "晴")
    $ show_hud_ribbon = True

    stop music fadeout 1.2
    scene bg conservatory_day with ocean_dissolve
    play sound "audio/sfx/sfx_door_chime.ogg"
    play music "audio/bgm/bgm_shiori_theme.ogg" fadein 1.5
    show glass_shimmer_dust

    narrator "昨夜、主鈴の下で『これからは隣で聴く』と誓い、今朝の約束を交わした。||昨夜在星汐主铃下许诺今后陪她倾听心音，我们顺势约好了今早相见。"
    narrator "まだ少し照れくさい朝の光の中、俺と栞は並んで花房の風鈴を調律している。||在带着几分青涩悸动的晨光里，我和栞肩并肩调校着花房里的古风铃。"
    show shiori neutral at pos_center, sprite_breathe with dissolve
    narrator "銀白の長髪が朝陽に透け、耳元の水色ガラスが涼やかに揺れた。||银白色的长发在晨光中近乎透明，耳畔的水蓝琉璃耳坠清脆微晃。"

    shiori "夏川くん、冷たい牛乳を二本買ってきました。……一本は、あなたのです。||夏川君，我买了两瓶冰牛奶。……其中这一瓶，是给你的。"
    play sound "audio/sfx/sfx_glass_clink.ogg"
    haruma "おっ、ありがとう栞。って、随分と冷たくてうまいな！||哦，谢谢你栞。哇，冰得恰到好处，真好喝！"
    show shiori smile at pos_center with dissolve
    shiori "あなたが好む温度を、昨日こっそり記憶しておきました。||因为我昨天偷偷记住了你最喜欢的温度。"
    narrator "淡々とした口調なのに、白い麻のショールをきゅっと握る指先が可愛い。||明明语气平淡如水，指尖却悄悄攥紧了纯白亚麻披肩的一角，可爱极了。"
    ramune "にゃあ〜♪||喵呜～♪"
    shiori "ラムネも賛成だそうです。……ところで、午後は少し町へ出ませんか。||波子好像也表示赞成呢。……对了，午后要不要稍微去镇上逛逛？"

    $ set_scene_meta("08.21", "汐见町 · 临海避雨小站", "骤雨转晴")
    scene bg station_rain with petal_dissolve
    play sound "audio/sfx/sfx_rain_glass.ogg"
    play music "audio/bgm/bgm_rain_hope.ogg" fadein 1.5

    narrator "海辺の書店帰りに通り雨に降られ、俺たちは無人の木造駅舎へ駆け込んだ。||从海边书店返程时突遇一阵太阳雨，我们双双跑进了无人的木质小站。"
    narrator "濡れた線路の向こうに薄い虹が架かり、軒下の空気はひんやりと澄んでいる。||湿润铁轨的尽头浮现出淡淡彩虹，屋檐下的空气清凉而澄澈。"

    show shiori neutral at pos_center with dissolve
    narrator "雫を払う俺の横で、栞の胸元のガラスプリズムがふいに澄んだ音を立てた。||就在我轻拂水珠时，栞胸前的透明玻璃棱镜忽然响起一声清越颤音。"
    play sound "audio/sfx/sfx_windchime_magic.ogg"
    with glass_flash

    show shiori surprised at pos_center, sprite_shock with dissolve
    shiori "……っ。今、風も吹いていないのに、プリズムが響きました。||……唔。刚才明明没有起风，棱镜却共鸣了。"
    haruma "えっ、誰かの心残りでも飛んできたのか？||咦，难道是有谁的遗憾随风飘过来了吗？"

    show shiori blush at pos_center, sprite_shy with dissolve
    narrator "栞はゆっくりと首を振り、頬を淡い桜色に染めながら俺の袖をそっと掴んだ。||栞轻轻摇了摇头，白皙脸颊染上一抹淡樱绯红，指尖轻扯住我的衣袖。"

    voice "audio/voice/shiori/rshiori_01.ogg"
    shiori "いいえ……これは、誰かの切ない後悔じゃありません。||不是的……这并不是谁的伤感与遗憾。"

    voice "audio/voice/shiori/rshiori_02.ogg"
    shiori "夏川くんの鼓動を聞いていると……胸の奥がとても温かいんです。||听着夏川君的心跳声……我胸口深处就会变得无比温暖。"

    shiori "ずっと一人で聴くのは寂しいと思っていたのに……あなたの隣は、眩しいです。||以前我总觉得听见心声是很寂寞的事……可在你身旁，一切都如此耀眼。"
    narrator "透明なガラス越しに世界を見ていた少女が、いま自ら半歩を踏み出してくれた。||一直隔着透明玻璃遥望世界的少女，此刻正鼓起勇气向我迈出那半步。"

    menu:
        "「俺も、栞といる時間が一番愛おしい。好きだよ、栞」||「我也最珍惜和栞在一起的时光。我喜欢你，栞」":
            $ add_affection("shiori", 1, "风铃轻响 · 心意微光 +1", "「雨后屋檐下的坦诚告白，彻底融化了半步距离。」")
            haruma "俺の方こそ、栞のことが好きだ。もう一人で寂しくさせたりしない。||该说这话的是我才对。我喜欢你，栞，再也不会让你一个人孤单了。"
        "「その冷たい指先、これからは俺がずっと温めるよ」||「这双微凉的指尖，从今往后就由我一直来温暖吧」":
            $ add_affection("shiori", 1, "风铃轻响 · 心意微光 +1", "「指尖相触的温度，胜过世间所有的风铃细语。」")
            haruma "俺に任せろよ。栞のことが大切なんだ……恋人として、隣にいてほしい。||交给我吧。我真心珍视着你……请你以恋人的身份，一直留在我身旁。"

    play sound "audio/sfx/sfx_heart_warm.ogg"
    show shiori blush at pos_center, sprite_shy with dissolve
    narrator "俺がそっと指を絡めると、栞は耳先まで真っ赤にして小さく肩をすくめた。||当我轻轻与她十指相扣时，栞瞬间耳尖通红，害羞地微微缩起肩膀。"

    voice "audio/voice/shiori/rshiori_03.ogg"
    shiori "……っ、近すぎます。でも……晴真くんと呼んでも、いいですか？||……唔、靠得太近了。可是……从今天起，我可以叫你晴真君吗？"

    haruma "ああ、何度でも呼んでくれ。||嗯，想叫多少次都可以。"
    show shiori smile at pos_center with dissolve
    shiori "……晴真くん。うん、とても優しい響きですね。||……晴真君。嗯，听起来真是好温柔的音色呢。"

    ## ------------------------------------------------------------------------
    ## 第 2 章：最后的失声主铃
    ## ------------------------------------------------------------------------

label reader_shiori_2:
    $ current_chapter = "栞线 Ch.2 · 最后的失声主铃"
    $ reader_anchor("reader_shiori_2")
    $ set_scene_meta("08.23", "海角山丘 · 旧玻璃花房", "午后")
    scene bg conservatory_day with sunlight_fade
    play music "audio/bgm/bgm_shiori_theme.ogg" fadein 1.2
    show glass_shimmer_dust

    narrator "恋人になって数日後の午後。花房の窓辺に七色の光斑が揺れていた。||成为恋人后的某个午后，玻璃花房的窗边摇曳着七彩斑斓的光斑。"
    show shiori smile at pos_center, sprite_breathe with dissolve
    narrator "作業の合間、栞はこくりと船を漕ぎ、そのまま俺の肩に頭を預けてくる。||休息间隙，栞像小猫般轻轻点了点头，顺势将小脑袋靠上了我的肩膀。"

    ramune "にゃっ！||喵！"
    narrator "膝に乗ろうとした白猫のラムネに、栞が半分眠そうな目でそっと囁いた。||看到白猫波子也想跳上膝头，栞半睁着惺忪的蓝眸，一本正经地小声商量。"

    voice "audio/voice/shiori/rshiori_04.ogg"
    shiori "ラムネ、だめです……晴真くんの右肩は、今日わたしの特等席ですから。||波子，不可以哦……晴真君的右肩，今天是我的专属特等席。"

    haruma "ぷっ……栞、いつの間にそんな可愛い独占欲を覚えたんだよ。||噗……栞，你什么时候学会这么可爱的独占欲了呀。"
    show shiori blush at pos_center, sprite_shy with dissolve
    shiori "……き、聞こえていましたか。忘れてください、今すぐ。||……你、你听见了吗。请立刻忘掉，现在马上。"

    play sound "audio/sfx/sfx_footsteps_wood.ogg"
    show hina happy at pos_left with dissolve
    show honoka smile at pos_right with dissolve
    hina "やっほー！二人とも仲良しだねー、冷たい麦茶と桃ゼリー持ってきたよ！||呀吼——！你们俩感情真好呀，我们带了冰麦茶和白桃果冻过来哦！"
    honoka "栞先輩、すごく穏やかで可愛いお顔になってますね！||栞学姐，你现在的表情好温柔好可爱呀！"
    shiori "陽菜さん、穂花さん……ありがとうございます。とても嬉しいです。||阳菜、穗花……谢谢你们。我真的很开心。"
    hina "じゃ、お邪魔はここまで！夕方は凛音とポスター貼ってくるからね！||好啦，打扰到此为止！傍晚我们还要跟凛音去贴海报，先溜啦！"
    hide hina with dissolve
    hide honoka with dissolve

    $ set_scene_meta("08.25", "海角山丘 · 旧玻璃花房", "黄昏")
    scene bg conservatory_dusk with ocean_dissolve
    play music "audio/bgm/bgm_warm_memory.ogg" fadein 1.5

    narrator "けれど風鈴展が迫るにつれ、最も大切な『星汐主鈴』だけがまだ沈黙していた。||然而随着风铃展临近，最珍贵的「星汐主铃」却依然沉默不语。"
    narrator "作業台に置かれた主鈴の深い氷裂を、栞が切なそうに見つめている。||望着工作台上布满深邃冰裂纹的主铃，栞的眼底泛起一丝隐忧。"

    sosuke "栞ちゃん……無理はせんでいい。その鈴はな、三十年前の別れの鈴なんだ。||小栞……别太勉强自己。那枚铃啊，是三十年前未能送出的告别之铃。"
    haruma "宗介さん、それって……俺の祖父さんと、栞のおばあさんの？||宗介叔，那难道是……我外公和栞的外婆一起吹制的吗？"
    sosuke "ああ。二人が想いを残したまま離れて、鈴に深いひびが入ったのさ。||是啊。他们留着未竟的牵挂天各一方，这枚风铃才生出了深深的裂痕。"

    show shiori sad at pos_center with dissolve
    narrator "老駅長が静かに席を外すと、栞は両手でショールを強く握りしめた。||老站长悄然离去后，栞双手用力攥紧了肩头的白色亚麻披肩。"

    voice "audio/voice/shiori/rshiori_05.ogg"
    shiori "幼い頃から、人の別れや涙ばかり聞こえて……自分が触れるのが怖かったんです。||从小我就总听见大人们临别时的叹息……一直害怕是自己触痛了别人。"

    shiori "だから最初は、この主鈴だけ直して、誰にも近づかず去るつもりでした。||所以最初我打算独自修好这枚主铃，不与任何人亲近就悄悄离开。"
    narrator "震える銀色のまつ毛を見て、俺は迷わず彼女の冷たい両手を包み込んだ。||看着她微微颤抖的银色睫毛，我毫不犹豫地用掌心包裹住她微凉的双手。"

    menu:
        "「ひびが鳴るのは、そこに愛があった証拠だよ」||「裂痕会作响，正是因为爱曾经来过的证明啊」":
            $ add_affection("shiori", 1, "风铃轻响 · 心意微光 +1", "「金缮补起的不只是玻璃，更是跨越三十年的温柔心意。」")
            haruma "誰かの涙を聴けるのは呪いじゃない。栞の優しさそのものなんだよ。||能听见他人的心意绝不是负担，那正是栞独一无二的温柔啊。"
        "「一人にしない。今度はずっと、俺が栞の声を聴く番だ」||「我不会让你孤单。这次换我一直倾听栞的心声」":
            $ add_affection("shiori", 1, "风铃轻响 · 心意微光 +1", "「守铃人不再孤身一人，从此有少年与她并肩听风。」")
            haruma "もう独りで背負わなくていい。これからは、二人で一緒に直そう。||不必再独自背负一切了。从今往后，由我们两个人一起来修复它吧。"

    $ unlock_cg("cg_shiori_repair")
    scene cg shiori_repair with sunlight_fade
    show glass_shimmer_dust
    narrator "俺は栞の手に自分の手を重ね、金継ぎ風の透明樹脂をそっとひびに沿わせた。||我将自己的手覆在栞的手背上，两人齐心将金缮风透明树脂细细填进裂痕。"
    play sound "audio/sfx/sfx_windchime_soft.ogg"

    voice "audio/voice/shiori/rshiori_06.ogg"
    shiori "晴真くんの手、すごく温かいです……これなら、きっと怖くありません。||晴真君的手，真的好温暖……有你在，我一定再也不会害怕了。"

    narrator "夕陽が二人の重ねた指先を照らし、主鈴の裂け目に金色の光が宿った。||夕阳照亮我们叠握的指尖，主铃的裂痕之中，悄然亮起了一道温柔的金光。"

    $ set_scene_meta("08.25", "晴真书桌 · 深夜金缮工坊", "星夜")
    scene bg workshop_night with dream_fade
    play music "audio/bgm/bgm_starry_promise.ogg" fadein 1.2
    narrator "その夜も俺の作業机に並んで座り、二人は主鈴が澄んだ輝きを取り戻すまで見守った。||那天深夜我们又并肩守在书桌前，一同静静守候着主铃重新绽放澄澈光华。"

    ## ------------------------------------------------------------------------
    ## 第 3 章：千铃共振之夜
    ## ------------------------------------------------------------------------

label reader_shiori_3:
    $ current_chapter = "栞线 Ch.3 · 千铃共振之夜"
    $ reader_anchor("reader_shiori_3")
    $ set_scene_meta("08.27", "旧玻璃花房 · 盛夏琉璃风铃展", "星夜")
    stop music fadeout 1.0
    scene bg conservatory_night with dream_fade
    play music "audio/bgm/bgm_miracle_epilogue.ogg" fadein 1.5

    narrator "盛夏琉璃風鈴展の夜。花房の穹頂には数百もの風鈴が星のように懸かっている。||盛夏琉璃风铃展的夜晚，花房穹顶悬满数百枚如星辰般璀璨的琉璃风铃。"
    narrator "俺と栞は花房の中央に立ち、修復を終えた『星汐主鈴』をそっと吊るした。||我和栞并肩立于花房中央，将彻底修复落成的「星汐主铃」轻轻挂上高架。"

    show shiori smile at pos_center with dissolve
    narrator "栞はそっと胸に手を当て、迷いのない澄んだ声で自らの願いを託す。||栞轻按胸口，用毫无迷茫的清澈声音，将自己的心愿倾注进风铃之中。"

    voice "audio/voice/shiori/rshiori_07.ogg"
    shiori "この海風の中で、晴真くんとずっと一緒に生きていきたいです――。||在这片温柔的海风里，我想和晴真君一直、一直并肩走下去——。"

    play sound "audio/sfx/sfx_windchime_magic.ogg"
    $ unlock_cg("cg_shiori_resonance")
    scene cg shiori_resonance with glass_flash
    show shinkai_bokeh_field
    show glass_shimmer_dust

    narrator "――チリン、と主鈴が澄み渡る長音を奏でた、まさにその瞬間。||——就在主铃发出一声澄澈悠长的清鸣那一刹那。"
    narrator "丘の上の数百もの琉璃風鈴が一斉に共鳴し、銀河のような光が夜空へ舞い上がった。||山丘上数百枚琉璃风铃齐声和鸣，宛如银河倾泻般的盛夏微光漫天飞舞！"

    hina "すごい……！花房ぜんぶが星空みたいだよ！！||太美了……！整座玻璃花房就像变成了一片星空！！"
    rion "三十年分の想いが、ぜんぶ報われたのね……綺麗だわ。||跨越三十年的心意，终于全部得到了温柔回应呢……真的太美了。"
    sosuke "お前たちの勝ちだ……この花房は、永遠に汐見町の宝物だな。||是你们赢了啊……这座玻璃花房，将成为汐见町永远的宝物。"

    narrator "満天の琉璃微光に包まれ、栞が潤んだ水色の瞳で俺を見つめる。||被漫天琉璃星屑温柔环绕，栞用微润的水蓝眼眸深深凝望着我。"
    play sound "audio/sfx/sfx_heart_warm.ogg"
    narrator "俺は彼女の頬をそっと包み、こぼれ落ちる光の中で優しく唇を重ねた。||我轻捧起她微烫的脸颊，在如梦似幻的流光之中温柔地吻了上去。"

    voice "audio/voice/shiori/rshiori_08.ogg"
    shiori "んっ……晴真くん。いま、世界で一番幸せな音が聞こえました。||唔……晴真君。就在刚刚，我听见了世界上最幸福的声音。"

    narrator "三十年の時を超えた奇跡の夜、守鈴人の心は完全に夏色へ溶けていった。||在跨越三十年时光的奇迹之夜，守铃人的心终于彻底融化进了盛夏微光。"

    ## ------------------------------------------------------------------------
    ## 终章：《从今往后的每一阵海风》
    ## ------------------------------------------------------------------------

label reader_shiori_4:
    $ current_chapter = "栞线 Epilogue · 从今往后的每一阵海风"
    $ reader_anchor("reader_shiori_4")
    $ set_scene_meta("07.18", "海角山丘 · 旧玻璃花房", "来年清晨")
    scene bg conservatory_day with sunlight_fade
    play sound "audio/sfx/sfx_windchime_soft.ogg"
    play music "audio/bgm/bgm_shiori_theme.ogg" fadein 1.5
    show shinkai_bokeh_field

    narrator "――翌年の初夏。不思議な心響は夏と共に穏やかな静寂へ還っていった。||——次年初夏。奇幻的「心响」随去年的盛夏落幕归于澄澈宁静。"
    narrator "もう他人の雑音に傷つくことはない。それでも花房の朝は、何より輝いている。||栞再也不会被旁人的叹息所困扰，而花房的每个清晨，却比往昔更加耀眼。"

    show shiori happy at pos_center, sprite_breathe with dissolve
    narrator "窓辺の朝陽を浴びた栞の胸元で、俺が新しく吹いた水色の風鈴が揺れた。||沐浴在窗畔晨光中的栞，胸前摇曳着我亲手为她新吹制的水蓝琉璃风铃。"
    haruma "似合ってるよ、栞。新しい風鈴、音はどうだ？||很适合你哦，栞。这枚新风铃，音色还合心意吗？"

    show shiori smile at pos_center with dissolve
    narrator "栞は軽やかに俺の手を取り、眩しい海へと顔を向けた。||栞笑意轻浅而明亮地牵起我的手，一同望向波光粼粼的湛蓝大海。"

    voice "audio/voice/shiori/rshiori_09.ogg"
    shiori "最高です。不思議な力が消えても、晴真くんの愛だけは毎日ちゃんと聞こえますから。||是最棒的音色。就算奇幻微光消失，唯独晴真君的爱意，我每天都能清晰听见。"

    haruma "そりゃあ毎日、言葉でも態度でも伝えるからな。||那当然，因为我每天都会用言语和行动好好告诉你的。"
    show shiori blush at pos_center, sprite_shy with dissolve
    shiori "……ふふ。これからも、毎朝の海風を二人で聴きましょうね、晴真くん。||……呵呵。从今往后的每一阵海风，我们也要一直一起聆听哦，晴真君。"

    narrator "清らかな潮風が花房を吹き抜け、二人の未来を祝うように風鈴が歌った。||清澈的海风穿堂而过，檐下风铃轻声歌唱，温柔祝福着两人的漫长未来。"

    ## ------------------------------------------------------------------------
    ## 结局达成 & 全通解锁检测
    ## ------------------------------------------------------------------------

    $ persistent.clear_shiori = True
    $ persistent.shiori_cleared = True
    play sound "audio/sfx/sfx_windchime_magic.ogg"
    scene bg title_seabreeze with dream_fade

    narrator "【白露栞 True End『これからのすべての潮風』達成】||【白露栞 True End《从今往后的每一阵海风》达成】"

    if persistent.clear_hina and persistent.clear_shiori and persistent.clear_honoka and persistent.clear_rion and not persistent.seen_true_epilogue:
        play sound "audio/sfx/sfx_windchime_magic.ogg"
        with glass_flash
        $ renpy.notify("主界面已解锁 True Epilogue《盛夏微光的彼端》！")
        narrator "四つの想いが琉璃風鈴に響き合いました――。||四份心意已在琉璃风铃中汇聚共鸣——。"
        narrator "タイトル画面にTrue Epilogueが解放されました！||主界面已解锁 True Epilogue《盛夏微光的彼端》！"

    stop music fadeout 1.5
    $ reader_finish()
    return
