## ============================================================================
## 《汐见风铃与盛夏微光》 — 浅羽穗花 个人线
## 路线标题：《白桃押花与初恋微光》
## 入口标签：route_honoka_start
## ============================================================================

label route_honoka_start:
    $ active_route = "honoka"
    $ current_chapter = "穗花线 Ch.1 · 梨涡里的草莓奶冻"
    $ reader_anchor("route_honoka_start")
    $ set_scene_meta("08.21", "海角山丘 · 阶梯海滨花圃", "午后")
    $ show_hud_ribbon = True

    stop music fadeout 1.2
    scene bg flower_terrace_day with petal_dissolve
    play sound "audio/sfx/sfx_ocean_breeze.ogg"
    play music "audio/bgm/bgm_honoka_theme.ogg" fadein 1.5
    show summer_petals_drift

    narrator "昨夜、月明かりの花壇で穂花を見送り『明日は手伝うよ』と約束した。||昨夜在月色花圃送穗花回家时，我们约好今天下午一起整理押花门票。"
    narrator "胸ポケットの押し花しおりを確かめながら、俺は階段花壇へ足を運んだ。||轻按着胸袋里的透明押花书签，我如约来到了微风轻拂的阶梯花圃。"
    narrator "海風に揺れる野花の階段花壇で、穂花が丁寧に押し花チケットを並べていた。||在海风轻拂的阶梯野花圃里，穗花正小心翼翼地整理着押花门票。"
    play sound "audio/sfx/sfx_footsteps_wood.ogg"
    show honoka neutral at pos_center, sprite_breathe with dissolve
    narrator "ふと手首をそっと押さえる仕草に気づき、俺は静かに歩み寄って花挟みを受け取る。||注意到她悄悄揉着微酸的手腕，我放轻脚步走过去，温柔接过了押花夹。"

    show honoka surprised at pos_center, sprite_shock with dissolve
    honoka "あっ、先輩……！大丈夫です、あと少しで終わりますから！||啊，前辈……！没关系的，还差一点点就能全部做完了！"
    haruma "頑張りすぎだよ、穂花。ほら、夕陽が綺麗な窓辺で少し休もう。||太拼命了啦，穗花。走吧，去晚霞最美的窗边稍微休息一会儿。"

    $ set_scene_meta("08.21", "潮风商店街 · 白帆咖啡屋", "晚霞")
    scene bg cafe_dusk with sunlight_fade
    play sound "audio/sfx/sfx_door_chime.ogg"
    play music "audio/bgm/bgm_sunset_confession.ogg" fadein 1.5

    narrator "茜色の光が差し込むカフェ白帆の窓辺で、穂花は小さな籐かごを置いた。||在茜色晚霞倾洒的白帆咖啡屋窗边，穗花轻轻放下了随身的小藤编篮。"

    $ unlock_cg("cg_honoka_dessert")
    scene cg honoka_dessert with petal_dissolve
    show shinkai_bokeh_field
    play sound "audio/sfx/sfx_glass_clink.ogg"

    honoka "先輩、あの……今日は特別に『白桃と苺の二層パンナコッタ』を作ったんです。||前辈，那个……今天我特地做了「双层白桃草莓奶冻」哦。"
    haruma "うわ、宝石みたいに透き通ってる……！いただきます、穂花。||哇，晶莹剔透得像宝石一样……！那我就不客气了，穗花。"
    narrator "口いっぱいに広がる優しい白桃の甘みと、ひんやり柔らかな口どけ。||温柔的白桃清甜瞬间在唇齿间化开，口感冰凉又绵软。"

    scene bg cafe_dusk with dissolve
    show honoka blush at pos_center, sprite_shy with dissolve
    narrator "穂花は胸元の押し花しおりをそっと握りしめ、頬に淡いえくぼを浮かべた。||穗花指尖轻攥胸前的透明押花书签，白皙脸颊浮现出一对浅浅梨涡。"
    narrator "それから小さく深呼吸をすると、少しだけ背伸びして真っ直ぐ俺の目を見つめる。||接着她轻轻深吸一口气，微微踮起脚尖，清澈地直视着我的眼睛。"

    voice "audio/voice/honoka/rhonoka_01.ogg"
    honoka "ずっと先輩に守られてばかりじゃ嫌なんです……不器用でもいいから、隣にいたくて。||我不想一直只被前辈保护着……就算笨拙一点，我也想站在你身旁。"

    voice "audio/voice/honoka/rhonoka_02.ogg"
    honoka "あの……穂花、先輩のことが大好きです。特別な存在になっても、いいですか？||那个……穗花，最喜欢前辈了。我可以成为只属于前辈的特别存在吗？"

    play sound "audio/sfx/sfx_heart_warm.ogg"
    narrator "白桃色の夕陽より透き通った、真っ直ぐで初恋みたいに眩しい告白だった。||那是比白桃色晚霞还要澄澈透明、直击心底的初恋告白。"

    menu:
        "「もちろん。俺もずっと、穂花のことが大好きだったよ」||「当然可以。我也一直最喜欢温柔又勇敢的穗花了」":
            $ add_affection("honoka", 1, "风铃轻响 · 心意微光 +1", "「晚霞与白桃甜香里，初恋的心意终于双向盛放。」")
            haruma "俺の方こそ、穂花を誰より大切にしたい。恋人になってくれるか？||该问这话的是我才对。我比谁都珍视穗花，愿意做我的恋人吗？"
        "「しおりみたいに、穂花との毎日を側で守りたい」||「就像这枚押花书签，我想在最近处珍藏你」":
            $ add_affection("honoka", 1, "风铃轻响 · 心意微光 +1", "「透明押花封存盛夏，也封存了两个人的心跳约定。」")
            haruma "好きだよ、穂花。これからは俺の一番近くで、その笑顔を見せてほしい。||我喜欢你，穗花。从今往后，请在我最近的地方绽放这份笑容吧。"

    show honoka happy at pos_center, sprite_hop with dissolve
    narrator "穂花の蜜桃色の瞳にぽろりと嬉しい涙が光り、両手でそっと俺の手を包んだ。||穗花蜜桃般的眼眸里闪过欢喜泪光，她双手轻柔地覆上了我的手背。"

    voice "audio/voice/honoka/rhonoka_03.ogg"
    honoka "はいっ……！えへへ、胸がいっぱいで、今にもお花が咲きそうです……！||嗯……！嘿嘿，心里满满的，感觉现在就要开出花来一样呢……！"

    ## ------------------------------------------------------------------------
    ## 第 2 章：初恋百分百糖度与玻璃花瓣
    ## ------------------------------------------------------------------------

label reader_honoka_2:
    $ current_chapter = "穗花线 Ch.2 · 初恋百分百糖度与玻璃花瓣"
    $ reader_anchor("reader_honoka_2")
    $ set_scene_meta("08.23", "海角山丘 · 阶梯海滨花圃", "晴")
    scene bg flower_terrace_day with sunlight_fade
    play music "audio/bgm/bgm_honoka_theme.ogg" fadein 1.2
    show shinkai_bokeh_field

    narrator "恋人になってからの穂花は、見ているだけで溶けそうなほど甘くて愛おしい。||成为恋人之后的穗花，可爱温柔得让人光是看着心都要融化了。"
    show honoka happy at pos_center, sprite_breathe with dissolve
    narrator "毎朝、海辺の小道でちょこんと背伸びして俺を待ち、お揃いのしおりを揺らす。||每天清晨她都会在海边花径踮脚等我，晃动着我们成对的透明押花书签。"

    show honoka blush at pos_center, sprite_shy with dissolve
    voice "audio/voice/honoka/rhonoka_04.ogg"
    honoka "晴真先輩……あ、呼び方、少しずつ慣れてきました。手を繋いで歩いてもいいですか？||晴真前辈……啊，这个称呼我渐渐习惯啦。可以牵着手散步吗？"

    haruma "うん、もちろんだよ。ほら、日陰側を歩こうな。||嗯，当然可以。来，走靠树荫的这一边吧。"
    narrator "手を繋ぐと、穂花は嬉しそうに腕を小さく揺らして柔らかな笑い声を立てた。||牵起手时，穗花便开心地轻晃着我的手臂，发出软绵绵的幸福笑声。"

    show rion smile at pos_right with dissolve
    show hina happy at pos_left with dissolve
    rion "まったく、ちゃんと日傘と麦茶は持ったの？穂花は無理しがちなんだから。||真是的，遮阳帽和冰麦茶都带好了吗？穗花这孩子总是容易勉强自己。"
    hina "ふふっ、でも晴真が隣なら安心だね！二人とも、お幸せにーっ！||呵呵，不过有晴真在旁边就完全放心啦！你们俩要一直甜甜的哦——！"
    honoka "凛音先輩、陽菜先輩、ありがとうございますっ！||凛音学姐、阳菜学姐，谢谢你们的关心！"
    hide rion with dissolve
    hide hina with dissolve

    $ set_scene_meta("08.23", "潮风商店街 · 白帆咖啡屋", "晴")
    scene bg cafe_day with ocean_dissolve
    play sound "audio/sfx/sfx_door_chime.ogg"
    narrator "その後はカフェ白帆の涼しい席で、お揃いの押し花しおりを眺めながら笑い合った。||随后我们溜进凉爽的白帆咖啡屋，端详着成对的押花书签轻声笑个不停。"

    $ set_scene_meta("08.24", "汐见町 · 临海木质小站", "微阴")
    stop music fadeout 1.0
    scene bg station_rain with ocean_dissolve
    play music "audio/bgm/bgm_rain_hope.ogg" fadein 1.5

    narrator "――けれど展示会直前の蒸し暑い午後、穂花は軽い夏バテで微熱を出してしまった。||——然而就在风铃展前夕闷热的午后，穗花因为轻微中暑发起了低烧。"
    narrator "熱はすぐ下がったものの、心配したご両親から準備を休むよう勧められたらしい。||虽然很快退了烧，可过度担心的父母却劝她退出风铃展彻底在家休养。"

    show honoka sad at pos_center with dissolve
    narrator "木陰のベンチで、穂花は白いレースのリボンを握りしめたまま小さく俯いていた。||坐在树荫长椅上，穗花低着头，指尖紧紧攥着领口的白色蕾丝蝴蝶结。"

    voice "audio/voice/honoka/rhonoka_05.ogg"
    honoka "私、昔から体が弱くて……またみんなの足を引っ張っちゃったんですね……。||我从小身体就比较弱……这次是不是又拖大家的后腿了呢……"

    honoka "せっかく晴真先輩と約束したのに、私ばかり迷惑をかけてばかりで……。||好不容易才和晴真前辈约好一起守护夏天，可我却净给别人添麻烦……"
    narrator "涙を堪えて震える肩を見て、俺はそっとハンカチで目元を拭い、優しく抱き寄せた。||看着她强忍泪水微微发抖的肩膀，我轻柔拭去她眼角水光，将她拥入怀中。"

    menu:
        "「迷惑じゃない。穂花の押し花が皆を笑顔にしてる」||「才不是添麻烦。穗花的押花让大家绽放笑容」":
            $ add_affection("honoka", 1, "风铃轻响 · 心意微光 +1", "「温柔从不是脆弱，她亲手封存的花香早已治愈了所有人。」")
            haruma "穂花の優しさは、誰にも真似できない一番の力なんだよ。||穗花这份细腻的温柔，是任何人都无法替代的最棒的力量啊。"
        "「代わりにやるんじゃない。休む計画も一緒に作ろう」||「我不会包办一切。一起规划休息的步调吧」":
            $ add_affection("honoka", 1, "风铃轻响 · 心意微光 +1", "「不再被当成易碎品呵护，而是作为平等的恋人并肩前行。」")
            haruma "涼しい時間帯だけ作業して、一緒にご両親にも本気を見せに行こう。||我们只在凉爽的时段工作，也一起向叔叔阿姨证明你的认真与成长吧。"

    show honoka blush at pos_center, sprite_shy with dissolve
    narrator "穂花は俺の胸で小さく頷くと、真っ直ぐに涙の跡が光る瞳を上げた。||穗花在我怀里轻轻点了点头，抬起眼，泪痕未干的蜜桃色眼眸亮得清澈。"

    voice "audio/voice/honoka/rhonoka_06.ogg"
    honoka "はい……！私、温室の中に隠れてるだけの子は卒業したいです！||嗯……！我想毕业了——不再当那个只躲在温室后方被保护的小孩！"

    ## ------------------------------------------------------------------------
    ## 第 3 章：并肩盛放的透明花书签
    ## ------------------------------------------------------------------------

label reader_honoka_3:
    $ current_chapter = "穗花线 Ch.3 · 并肩盛放的透明花书签"
    $ reader_anchor("reader_honoka_3")
    $ set_scene_meta("08.25", "海角山丘 · 旧玻璃花房", "晴")
    scene bg conservatory_day with sunlight_fade
    play music "audio/bgm/bgm_conservatory.ogg" fadein 1.2

    narrator "次の日、俺たちは作業と休憩の計画表、それに押し花短冊の試作品を携え浅羽家を訪ねた。||隔天，我们带着详细的作息规划与全套押花短册样品，郑重拜访了浅羽家。"
    narrator "穂花が『先輩と一緒にこの夏を守り切りたい』と凛と語った姿に、ご両親は涙ぐんで頷いた。||当穗花挺直脊背说出「我想和前辈一起守住这个夏天」时，父母红着眼眶欣慰点头。"

    $ set_scene_meta("08.27", "旧玻璃花房 · 盛夏琉璃风铃展", "星夜")
    scene bg conservatory_night with dream_fade
    play sound "audio/sfx/sfx_windchime_magic.ogg"
    play music "audio/bgm/bgm_festival.ogg" fadein 1.5
    show glass_shimmer_dust

    narrator "そして迎えた風鈴展の夜――全ての琉璃風鈴の下に、穂花の押し花短冊が揺れた。||终于迎来了风铃展之夜——每一枚琉璃风铃下方，都垂挂着穗花的透明押花短册。"
    narrator "柔らかな光を受けた花びらが宙に浮かぶ花海のように煌めき、会場中が感嘆に包まれる。||在柔光映照下，花瓣宛如浮于半空的微光花海般璀璨，整座花房回荡着由衷赞叹。"

    shiori "穂花さんの押し花のおかげで、風鈴の音がもっと優しくなりましたね。||多亏了穗花的押花短册，风铃的声音听起来变得更加温柔了呢。"
    kotoha "来客アンケートも大絶賛！穂花ちゃん、本当にお疲れさま！||观众问卷也是清一色的盛赞！小穗花，真的辛苦啦！"
    takumi "晴真、明日は花壇で二人きりの打ち上げ決定だな！||晴真，明天你们俩在花圃单独办庆功约会，就这么定啦！"

    $ set_scene_meta("08.28", "海角山丘 · 阶梯海滨花圃", "晴昼微风")
    stop music fadeout 1.0
    scene bg flower_terrace_day with petal_dissolve
    play music "audio/bgm/bgm_miracle_epilogue.ogg" fadein 1.5
    play sound "audio/sfx/sfx_windchime_magic.ogg"

    $ unlock_cg("cg_honoka_flowers")
    scene cg honoka_flowers with petal_dissolve
    show summer_petals_drift
    show shinkai_bokeh_field

    narrator "翌朝、澄み渡る青空の下。階段花圃を吹き抜ける潮風に桜色の花びらが舞い上がる。||次日清晨，澄澈晴空之下，海风拂过阶梯花圃，卷起满天轻盈飞舞的粉白花瓣。"
    narrator "純白のワンピースを揺らし、穂花は胸元の押し花しおりをそっと差し出した。||纯白连衣裙随风轻扬，穗花弯起甜甜的梨涡，轻捧着透明押花书签望向我。"

    voice "audio/voice/honoka/rhonoka_07.ogg"
    honoka "晴真くん……やり遂げましたね。私、あなたの隣で本当に強くなれました。||晴真君……我们一起做到啦。站在你身旁，我真的变得勇敢了呢。"

    haruma "ああ、最高の夏だったよ。穂花のおかげで、花房も俺の心も満開だ。||嗯，这是最棒的夏天。多亏了穗花，玻璃花房和我的心里都开满了花。"
    narrator "花びらが二人の肩を掠めた瞬間、穂花は顔を真っ赤にしながらそっと背伸びをした。||就在花瓣掠过两人肩头的刹那，穗花红着脸颊，轻轻踮起了脚尖。"

    voice "audio/voice/honoka/rhonoka_08.ogg"
    honoka "ご褒美……穂花からも、あげていいですか？……ちゅっ。||奖励……这一次，可以由穗花送给晴真君吗？……啾。"

    play sound "audio/sfx/sfx_heart_warm.ogg"
    narrator "頬から唇へと移った柔らかな温もりに、白桃みたいな甘い初恋の香りが満ちた。||如羽毛般轻柔的温热落在唇畔，漫天花瓣间弥漫着白桃般清甜的初恋气息。"

    ## ------------------------------------------------------------------------
    ## 终章：《夹在明年盛夏里的书签》
    ## ------------------------------------------------------------------------

label reader_honoka_4:
    $ current_chapter = "穗花线 Epilogue · 夹在明年盛夏里的书签"
    $ reader_anchor("reader_honoka_4")
    $ set_scene_meta("07.20", "海角山丘 · 阶梯海滨花圃", "来年盛夏")
    scene bg flower_terrace_day with sunlight_fade
    play sound "audio/sfx/sfx_ocean_breeze.ogg"
    play music "audio/bgm/bgm_honoka_theme.ogg" fadein 1.5
    show summer_petals_drift

    narrator "――そして一年後の初夏。すっかり元気になった穂花が花圃を軽やかに駆けてくる。||——转眼到了次年初夏。身体越来越健康轻盈的穗花，在花圃中轻快地朝我跑来。"
    show honoka happy at pos_center, sprite_hop with dissolve
    narrator "朝の光を浴びた淡い茶色の髪と、頬に浮かぶ可愛らしいえくぼ。||沐浴着晨光的浅樱奶茶棕短发微微蓬松，脸颊绽放出最治愈的淡淡梨涡。"

    honoka "晴真くん、お待たせしました！はい、新しいお揃いの押し花しおりですっ！||晴真君，久等啦！呐，这是我新做的成对押花玻璃书签哦！"
    narrator "穂花は慣れた手つきで、俺のカメラストラップに新しいガラスしおりを結んでくれた。||穗花动作轻巧熟练地将崭新的双人押花书签，系在了我的胶片相机背带上。"

    show honoka smile at pos_center with dissolve
    voice "audio/voice/honoka/rhonoka_09.ogg"
    honoka "このしおりに、晴真くんと穂花の毎年の夏を、ぜんぶ大切に閉じ込めましょうね！||让我们用这枚书签，把晴真君和穗花的每一个夏天，都好好珍藏起来吧！"

    haruma "ああ。来年も再来年も、ずっと二人で花を摘みに行こうな、穂花。||嗯。明年、后年，还有以后的每一年，我们都一起去采盛夏的花吧，穗花。"
    show honoka blush at pos_center, sprite_shy with dissolve
    honoka "えへへ……はいっ！ずーっと、晴真くんのお隣にいますね！||嘿嘿……好呀！穗花要一辈子都站在晴真君身边哦！"

    play sound "audio/sfx/sfx_camera_shutter.ogg"
    narrator "透明なガラスの向こうで、二人の初恋は今年も瑞々しく咲き続けている。||透过晶莹的押花玻璃书签，属于两人的纯甜初恋，今年也在海风里灿烂盛放。"

    ## ------------------------------------------------------------------------
    ## 结局达成 & 全通解锁检测
    ## ------------------------------------------------------------------------

    $ persistent.clear_honoka = True
    $ persistent.honoka_cleared = True
    play sound "audio/sfx/sfx_windchime_magic.ogg"
    scene bg title_seabreeze with dream_fade

    narrator "【浅羽穂花 True End『来年の夏を挟むしおり』達成】||【浅羽穗花 True End《夹在明年盛夏里的书签》达成】"

    if persistent.clear_hina and persistent.clear_shiori and persistent.clear_honoka and persistent.clear_rion and not persistent.seen_true_epilogue:
        play sound "audio/sfx/sfx_windchime_magic.ogg"
        with glass_flash
        $ renpy.notify("主界面已解锁 True Epilogue《盛夏微光的彼端》！")
        narrator "四つの想いが琉璃風鈴に響き合いました――。||四份心意已在琉璃风铃中汇聚共鸣——。"
        narrator "タイトル画面にTrue Epilogueが解放されました！||主界面已解锁 True Epilogue《盛夏微光的彼端》！"

    stop music fadeout 1.5
    $ reader_finish()
    return
