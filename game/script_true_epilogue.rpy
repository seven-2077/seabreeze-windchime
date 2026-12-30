## ============================================================================
## 《汐见风铃与盛夏微光》 — 全通解锁 · True Epilogue
## 尾声标题：《盛夏微光的彼端》
## 入口标签：true_epilogue_start
## ============================================================================

label true_epilogue_start:
    $ active_route = "true_epilogue"
    $ current_chapter = "True Epilogue · 盛夏微光的彼端"
    $ reader_anchor("true_epilogue_start")
    $ set_scene_meta("08.29", "海角山丘 · 旧玻璃花房", "晴昼微光")
    $ show_hud_ribbon = True

    stop music fadeout 1.2
    scene bg conservatory_day with sunlight_fade
    play sound "audio/sfx/sfx_door_chime.ogg"
    play music "audio/bgm/bgm_conservatory.ogg" fadein 1.5
    show shinkai_bokeh_field
    show glass_shimmer_dust

    narrator "盛夏琉璃風鈴展が大成功を収め、旧ガラス花房の永久保存が決まった翌朝。||盛夏琉璃风铃展圆满落幕，旧玻璃花房正式获准永久保留的次日清晨。"
    narrator "入り口に真新しい『汐見町・星汐風鈴工房』の銘板が掛かり、朝陽に輝いている。||门口挂上了崭新的「汐见町·星汐风铃工坊」木牌，在盛夏晨光里熠熠生辉。"

    show hina happy at pos_left with dissolve
    show shiori smile at pos_midleft with dissolve
    show honoka happy at pos_midright with dissolve
    show rion smile at pos_right with dissolve

    hina "わあーっ！本当に本当に、この花房を守り抜いたんだね、みんな！！||哇——！我们真的、真的把这座玻璃花房守下来了呢，大家！！"
    rion "まったく、誰かさんが計画書を何度も書き直した甲斐があったってもんよ。||真是的，也不枉某人熬了那么多夜反复修改企划书和预算表呀。"
    honoka "お祝いに冷たい苺パンナコッタを人数分作ってきました！どうぞ召し上がれ！||为了庆祝，我按大家的人数做了冰镇草莓奶冻哦！请慢用！"
    shiori "花房の風鈴たちも、今朝はいつも以上に嬉しそうに歌っています。||花房里的风铃们，今天早晨也唱得比平时更加欢快呢。"

    play sound "audio/sfx/sfx_glass_clink.ogg"
    takumi "よし、じゃあ復興委員会の完全勝利に――冷たい麦茶で乾杯だーっ！||好，那就为玻璃花房复兴委员会的彻底胜利——举起冰麦茶干杯吧！"
    play sound "audio/sfx/sfx_camera_shutter.ogg"
    kotoha "はいっ、記念写真撮りまーす！みんな最高の笑顔でチーズ！||来来来，拍大合照咯！大家摆出最棒的笑容，茄子——！"
    ramune "にゃあ〜♪||喵呜～♪"

    hide hina with dissolve
    hide shiori with dissolve
    hide honoka with dissolve
    hide rion with dissolve

    play music "audio/bgm/bgm_warm_memory.ogg" fadein 1.5
    narrator "笑い声がひと段落した頃、老駅長の海原宗介さんが穏やかに湯呑を置いた。||欢笑声暂歇时，老站长海原宗介轻轻放下茶杯，目光温柔地望向玻璃穹顶。"
    sosuke "晴真、栞ちゃん、そしてみんな……実はまだ話していなかった昔話があるんだ。||晴真、小栞，还有大家……其实还有一段三十年前的往事，我一直没来得及讲。"

    haruma "昔話……三十年前、この花房を建てた頃のことですか？||往事……是指三十年前，外公他们建起这座玻璃花房时的故事吗？"
    sosuke "晴真の祖父さんと栞ちゃんのおばあさん、それに俺の三人で建てたんだよ。||那是晴真的外公、小栞的外婆，还有年轻时的我一起建起来的。"

    show shiori surprised at pos_center with dissolve
    shiori "宗介さんも、お二人の仲間だったのですか……？||宗介先生，当年也和外婆他们并肩同行吗……？"
    sosuke "そうさ。汐見の石英白砂で風鈴を吹き、三人でこんな約束をしたんだよ。||没错。我们用汐见海角的白砂吹制出琉璃风铃，在海风里定下了这样的约定。"
    sosuke "『離れ離れになっても、海風が風鈴を鳴らせば、盛夏の微光が想いを届けてくれる』ってな。||「哪怕将来天各一方，只要海风吹响风铃，盛夏的微光就会把祝福送到远方。」"

    play sound "audio/sfx/sfx_page_turn.ogg"
    show shiori neutral at pos_center with dissolve
    narrator "宗介さんが閉じた古い花房台帳の端から、水染みの滲んだ頁が覗いた。||宗介叔合上泛黄的花房档案册时，书角悄悄露出一页被水渍晕开的附页。"
    shiori "宗介さん……その次の頁に『秋の約・汐見書閣にて再び』とあります。||宗介先生……下一页被水渍晕开的地方，写着「秋之约·汐见书阁再会」。"
    sosuke "おや、よく見つけたね。二学期が始まったら、秋桜の続きを話してあげよう。||哦呀，被你发现啦。等九月新学期开学，我再把旧图书室的续篇讲给你们。"
    haruma "汐見書閣……夏の終わりは、まだ物語の途中ってことか。||汐见书阁……看来盛夏的落幕，只是下一段故事的温柔序章啊。"
    hide shiori with dissolve

    narrator "三十年前の優しい約束が、いまこうして俺たちへ真っ直ぐ繋がっていたのだ。||三十年前那份温柔的盛夏约定，跨越漫长时光，如今正真切地延续在我们手中。"
    haruma "だから心響の風鈴は、誰かを傷つける力じゃなく、想いを繋ぐ光だったんですね。||原来如此……「心响」从来都不是束缚，而是把温柔心意连结起来的盛夏微光啊。"
    sosuke "その通り。さあみんな、それぞれの夏の願いを、中央の風鈴架に結んでおいで。||正是如此。来吧孩子们，把你们各自的盛夏心愿，也系到正中的风铃架上去吧。"

    stop music fadeout 1.0
    play music "audio/bgm/bgm_miracle_epilogue.ogg" fadein 1.5
    play sound "audio/sfx/sfx_page_turn.ogg"

    narrator "俺たちは色とりどりの短冊に想いを記し、光溢れる中央の風鈴へそっと結んでいく。||我们各自在五彩短册上写下心愿，轻轻系在了阳光流淌的中央风铃架上。"

    show hina happy at pos_center, sprite_hop with dissolve
    voice "audio/voice/hina/rhina_10.ogg"
    hina "来年もちょうど今日みたいに、みんなで潮風坂を駆け上がれますように！||愿明年的今天，大家也能像这样迎着海风，笑着奔跑在碧海坡道上！"
    hide hina with dissolve

    show shiori smile at pos_center, sprite_breathe with dissolve
    voice "audio/voice/shiori/rshiori_10.ogg"
    shiori "この花房で聴いた優しい声が、いつまでも潮風と響き合いますように。||愿在这座花房听见的每一句温柔话语，永远与海风一同清澈回响。"
    hide shiori with dissolve

    show honoka happy at pos_center, sprite_breathe with dissolve
    voice "audio/voice/honoka/rhonoka_10.ogg"
    honoka "みんなの笑顔が、押し花みたいに色褪せず咲き続けますようにっ！||愿大家的每一张笑脸，都像透明押花一样永不褪色、永远灿烂盛放！"
    hide honoka with dissolve

    show rion smile at pos_center, sprite_breathe with dissolve
    voice "audio/voice/rion/rrion_10.ogg"
    rion "……また来年も、このうるさくて最高な仲間と夏を迎えられますように、ね！||……愿明年夏天，还能和这群又吵闹又最棒的伙伴们再次并肩相聚，哼！"
    hide rion with dissolve

    ramune "にゃあん♪||喵呜～♪"
    narrator "白猫のラムネが軽やかに窓辺へ飛び乗った瞬間、爽やかな潮風が花房を吹き抜けた。||白猫波子轻巧跃上窗台的瞬间，一阵澄澈盛夏海风穿堂而过。"

    play sound "audio/sfx/sfx_windchime_magic.ogg"
    $ unlock_cg("cg_true_epilogue")
    scene cg true_epilogue with sunlight_fade
    show shinkai_bokeh_field
    show summer_petals_drift
    show glass_shimmer_dust

    narrator "――チリン、チリリン、と数百の琉璃風鈴が一斉に澄み渡る和音を奏でる。||——叮铃、叮铃铃，数百枚手工琉璃风铃齐声奏出晶莹澄澈的盛夏和声。"
    narrator "七色の稜光が床にも空にも満ちて、まるで夏そのものが微笑んでいるようだった。||七彩棱光洒满地板与穹顶，宛如盛夏本身正朝我们温柔微笑。"

    play sound "audio/sfx/sfx_heart_warm.ogg"
    haruma "……忘れないよ。この海も、この風鈴の音も、みんなと過ごした夏の日々も。||……我永远不会忘记。这片蔚蓝大海、清脆风铃声，还有和大家共度的盛夏光阴。"
    narrator "汐見線の単節電車が遠く海堤を走り抜け、軽やかな踏切の音が夏空へ溶けていく。||远方汐见线单节电车轻快驶过海堤，叮当道口铃声融进了高远澄澈的夏日晴空。"
    narrator "季節が巡っても、海風が吹くたびに、盛夏の微光は何度でも蘇る――。||纵使四季流转，只要海风吹响风铃，盛夏微光便会一次次重逢——。"

    ## ------------------------------------------------------------------------
    ## 全篇致谢与归返主界面
    ## ------------------------------------------------------------------------

    $ persistent.seen_true_epilogue = True
    play sound "audio/sfx/sfx_ocean_breeze.ogg"
    scene bg title_seabreeze with dream_fade

    narrator "――『汐見風鈴と真夏の微光』全ルート完走、誠にありがとうございました。||——《汐见风铃与盛夏微光》全线通关，衷心感谢您的陪伴与游玩。"
    narrator "また来年の夏、汐見町の青い海と風鈴の音色でお会いしましょう。||愿来年盛夏海风再起时，我们于汐见町的碧海晴空与风铃清音中再度重逢。"

    stop music fadeout 2.0
    $ reader_finish()
    return
