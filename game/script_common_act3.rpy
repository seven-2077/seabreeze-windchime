## ============================================================================
## 《汐见风铃与盛夏微光》 — 主线第三幕：仲夏高潮与风铃展前夜篇（第 8–10 章）
## 严格遵守 ENGINE_CONTRACT.md：双语 ja||zh、防超框字数红线、统一资产路径
## ============================================================================

label common_ch08:
    $ current_chapter = "第8章 · 镇公所中期审核与小镇的应援"
    $ reader_anchor("common_ch08")
    $ set_scene_meta("08.13", "海角山丘 · 旧玻璃花房", "晴")

    scene bg conservatory_day with sunlight_fade
    play music "audio/bgm/bgm_comedy.ogg" fadein 0.8
    show shinkai_bokeh_field

    "八月十三日。ついに町役場の担当者が訪れる、中間審査の日がやってきた。||八月十三日，镇公所专员前来视察的中期审核日终于到来。"
    "朝から全員そわそわしていたけれど、真っ先に駆けつけたのは意外な応援団だった。||清早大家正紧张得手心冒汗，率先赶到花房的却是一支意想不到的应援团。"

    sosuke "おーい、みんな！商店街の連中と学校の先生方から署名が届いたぞ！||喂，孩子们！商店街的店主和学园老师们联名送来应援请愿书啦！"

    kotoha "白帆カフェのマスターも『絶対残してほしい』って新聞に載せてくれたよ！||白帆咖啡屋老板也接受我们新闻部采访，力挺玻璃花房永久保留呢！"

    takumi "すげえな汐見町！これもう町ぐるみで俺たちの味方じゃん！||太给力了吧汐见町！这简直是全镇居民都在替咱们撑腰啊！"

    "それでも、厳しい顔で現れた審査員は最初、安全面や集客を細かく問いただした。||饶是如此，神情严肃的审核专员一开始还是逐项追问了安全与客流预案。"

    show honoka sad at pos_center with dissolve
    honoka "うう、審査員さんすごく真剣で……ちゃんと伝わるでしょうか……||呜，审核专员看起来好严肃……我们的心意能传达到吗……"

    haruma "大丈夫、俺たちが積み上げてきた全部を見せよう！||别担心，把咱们这一整个月攒下来的心血全部亮出来吧！"
    hide honoka with dissolve

    "俺たちは一歩も引かず、この一ヶ月の努力と町の想いをすべて披露した！||我们一步未退，堂堂正正展示了一个月来全员与小镇共同倾注的心血！"

    play music "audio/bgm/bgm_rion_theme.ogg" fadein 0.8
    show rion neutral at pos_center with dissolve
    voice "audio/voice/rion/c08_rion_01.ogg"
    rion "収支計画も安全導線も完璧よ！さあ、どこからでもチェックしてちょうだい！||收支预算和安全动线全部万无一失！来吧，哪里都可以放心抽查！"

    "完璧に製本された分厚い企画書を前に、審査員も思わず目を見張った。||看着装帧齐整、数据严谨的企划书，审核专员忍不住露出惊叹神色。"

    show hina happy at pos_left, sprite_hop with dissolve
    voice "audio/voice/hina/c08_hina_01.ogg"
    hina "商店街のみんなの笑顔写真ボードも大好評だって！やったね晴真！||商店街大家的笑脸胶片展板也大获好评诶！太棒了晴真！"

    show honoka smile at pos_right with dissolve
    voice "audio/voice/honoka/c08_honoka_01.ogg"
    honoka "押し花入りの招待チケットも『宝物にしたい』って褒めてもらえました♪||审核员还夸我们的押花入场券精致得“想当成宝物收藏”呢♪"

    haruma "みんなが本気で向き合ってきたからこそ、ちゃんと想いが伝わったんだな。||正因为大家都倾注了真心，这份热情才稳稳传达到了对方心里啊。"

    hide hina with dissolve
    hide honoka with dissolve
    hide rion with dissolve

    "そして仕上げに、栞が修復済みの三つの古風鈴にそっと風を送った。||最后压轴时刻，白露栞轻轻拨动修补如初的三枚古风铃。"

    play music "audio/bgm/bgm_warm_memory.ogg" fadein 1.2
    play sound "audio/sfx/sfx_windchime_soft.ogg"
    show shiori smile at pos_center with dissolve
    voice "audio/voice/shiori/c08_shiori_01.ogg"
    shiori "――聞いてください。これが、汐見町の夏が繋いできた音色です。||——请听，这就是汐见町的夏天一路传承下来的澄澈铃音。"

    "澄んだ和音が花房の隅々まで染み渡り、厳しい審査員の頬もふっと緩んだ。||清脆和声浸润了玻璃花房每个角落，原本严肃的审核专员也欣慰颔首。"
    "やがて審査員が静かに頷き、承認印を押した書類を宗介さんへ手渡す――||片刻静默后，审核专员微笑颔首，将盖好批准章的文件郑重递给老站长——"

    sosuke "……全会一致で中間審査通過だ！『真夏の琉璃風鈴展』、正式開催決定！||……全票通过中期审核！“盛夏琉璃风铃展”正式获准举办啦！"

    "歓声がガラスのドームに響き渡り、白猫のラムネまで嬉しそうに鳴いた。||欢呼声震响整座玻璃穹顶，连白猫波子都开心地翘起尾巴叫了一声。"

    ramune "にゃあん♪||喵呜♪"

    hide shiori with dissolve

    $ set_scene_meta("08.13", "潮风商店街 · 白帆咖啡屋", "黄昏")
    scene bg cafe_dusk with ocean_dissolve
    play sound "audio/sfx/sfx_door_chime.ogg"
    play music "audio/bgm/bgm_summer_daily.ogg" fadein 1.0

    "夕方、みんなでお祝いに白帆カフェへ駆け込み、冷たいラムネを掲げた！||傍晚，全员欢呼着冲进白帆咖啡屋，举起了冰镇透亮的波子汽水！"

    play sound "audio/sfx/sfx_glass_clink.ogg"
    haruma "やったな、みんな！今度の夏祭り、盛大に打ち上げしようぜ！||太好了大家！这周的汐见花火夏祭，咱们好好庆祝一番吧！"

    jump common_ch09


## ============================================================================
## 第 9 章：汐见花火夏祭·盛夏浴衣之夜
## ============================================================================

label common_ch09:
    $ current_chapter = "第9章 · 汐见花火夏祭·盛夏浴衣之夜"
    $ reader_anchor("common_ch09")
    $ set_scene_meta("08.16", "汐见町 · 汐见海堤花火夏祭", "晴夜")

    scene bg festival_night with dream_fade
    play music "audio/bgm/bgm_festival.ogg" fadein 1.2
    show glass_shimmer_dust

    "八月十六日。汐見丘の参道と海堤に、暖かい橙色の提灯がずらりと灯った。||八月十六日晚，汐见丘参道与海堤旁挂满了暖橙色夏祭灯笼。"
    "屋台の甘い匂いと太鼓の音の中、浴衣姿の四人が俺たちの前に現れた。||在苹果糖甜香与太鼓声里，换上精致浴衣的四位少女款款走来。"

    show hina happy at pos_center, sprite_hop with dissolve
    voice "audio/voice/hina/c09_hina_01.ogg"
    hina "じゃーん！向日葵柄の浴衣、どうどう？似合ってるかな、晴真！||当当！这身向日葵纹样浴衣怎么样？晴真，我穿好看吗！"

    haruma "うわっ、すごく眩しいな。まさに夏祭り一番の主役って感じだ。||哇，太耀眼了。简直就是今晚夏祭最亮眼的主角嘛。"

    hide hina with dissolve
    show shiori blush at pos_center, sprite_shy with dissolve
    voice "audio/voice/shiori/c09_shiori_01.ogg"
    shiori "あの……水紋の浴衣なんて初めてで、少しそわそわしてしまいます。||那个……我还是第一次穿水纹浴衣，稍微有点静不下心来呢。"

    haruma "すごく綺麗だよ、栞。夜空と琉璃の色がよく似合ってる。||特别美哦，栞。夜空般的浅绀蓝和你的琉璃发簪绝配。"

    hide shiori with dissolve
    show honoka blush at pos_center, sprite_shy with dissolve
    voice "audio/voice/honoka/c09_honoka_01.ogg"
    honoka "せ、先輩……白桃色の浴衣、変じゃないでしょうか？ちょっと緊張して……||前、前辈……这身白桃色浴衣，穿起来不会奇怪吧？我好紧张……"

    haruma "全然変じゃない。レースの帯まで可愛くて、見惚れちまったよ。||一点也不奇怪。连纯白薄纱带结都可爱得让我看呆了。"

    hide honoka with dissolve
    show rion blush at pos_center, sprite_shy with dissolve
    voice "audio/voice/rion/c09_rion_01.ogg"
    rion "じ、じろじろ見すぎよバカ！星空柄の浴衣くらい、別に普通でしょ……！||别、别一直盯着看呀笨蛋！星空纹样的浴衣有什么好稀奇的……！"

    haruma "いや、めちゃくちゃ似合ってて驚いただけだって。髪飾りも可愛いな。||不是啦，是真的好看得让人吓一跳。铃铛发带也很配你。"

    hide rion with dissolve

    "全員揃ったところで、金魚すくいに射的、りんご飴と夏祭りを全力満喫！||全员集合后，捞金鱼、射击摊、苹果糖，把盛夏祭典玩了个痛快！"
    "拓海が金魚すくいのポイを三秒で破って絶叫し、琴葉が涙目で爆笑していた。||拓海捞金鱼三秒就把纸网戳破惨叫出声，笑得琴叶眼泪都快出来了。"
    "射的の屋台では俺が小さなガラス玉の根付を撃ち落とし、歓声が上がる。||在射击摊前，我一枪击落了一枚透明玻璃珠吊坠，引得大家齐声欢呼。"

    kotoha "はいみんな、提灯の下でぎゅっと寄ってー！浴衣記念写真撮るよっ！||来来来大家，灯笼下面靠紧一点！拍一张盛夏浴衣大合照哦！"

    play sound "audio/sfx/sfx_camera_shutter.ogg"
    "浴衣姿の笑顔が夜風に揺れ、かけがえのない夏祭りの夜が最高潮を迎える。||浴衣少女们的明媚笑颜在夏夜微风里摇曳，祭典气氛步入最高潮。"

    "やがて海の上から、胸の奥まで震わせる大きな打ち上げ音が響き渡る――||不久后，辽阔海面上空传来震彻心扉的烟花升空轰鸣——"

    play sound "audio/sfx/sfx_fireworks.ogg"
    scene cg common_festival with glass_flash
    $ unlock_cg("cg_common_festival")
    show glass_shimmer_dust

    "――ドォォン！！夜空いっぱいに、宝石みたいな大輪の花火が咲き誇った。||——轰隆！！漫天繁星夜空下，宝石般璀璨的盛大烟火轰然绽放。"
    "海面に映る極彩色の光が、笑顔で見上げるみんなの横顔をそっと染め上げる。||倒映在海面的七彩流光，温柔染亮了仰望夜空的每一张动人侧脸。"

    hina "わぁっ……！きれい……！この夏、ずっと忘れられないね！||哇啊……！好美……！这个夏天，一辈子都不会忘记啦！"
    shiori "光の粒が、まるで空いっぱいの風鈴みたいですね。||飘落的光点，就像挂满整个夜空的琉璃风铃呢。"
    honoka "みなさんと一緒に花火が見られて、穂花、とっても幸せです……！||能和大家一起看夏祭烟火，穗花觉得好幸福呀……！"
    rion "……うん。本当に、頑張ってよかったわね。||……嗯。这段时间那么拼命，真的太值得了呢。"

    scene bg festival_night with ocean_dissolve
    play music "audio/bgm/bgm_dusk_tender.ogg" fadein 1.2

    "打ち上げの余韻が漂う中、拓海と琴葉が気を利かせて少し先に歩いてくれた。||烟火余韵未散，拓海和琴叶默契地眨眨眼，先一步朝灯笼摊位溜走了。"
    "潮風の吹く海堤と石段。夏祭りの後半、誰と一緒に歩こうか？||晚风轻拂的海堤与石阶，夏祭后半程，我想邀请谁一起漫步呢？"

    menu:
        "陽菜と手を繋いで海堤を歩く||和阳菜并肩漫步海堤吹晚风":
            $ add_affection("hina", 2, "风铃轻响 · 日向阳菜 +2", "烟火余光下，她悄悄勾住了我的小指。")
            show hina blush at pos_center, sprite_shy with dissolve
            hina "ねえ晴真、はぐれないように……少しだけ、手、繋いでもいい？||呐晴真，为了别在人群里走散……稍微牵一下手，可以吗？"
            "温かな指先がそっと重なり、陽菜の向日葵の髪飾りが夜風に揺れる。||温热的指尖轻轻相扣，阳菜耳畔的向日葵发饰在夏夜海风里轻晃。"
            show hina smile at pos_center with dissolve
            hina "えへへ……花火より、晴真の横顔のほうがずっとドキドキしたよ。||嘿嘿……比起天上的烟花，看着晴真的侧脸才更让人心跳加速呢。"
            hide hina with dissolve

        "栞と提灯の石段から海を見る||陪栞登上灯笼石阶眺望星海":
            $ add_affection("shiori", 2, "风铃轻响 · 白露栞 +2", "她颈间的玻璃棱镜映出星光，静静靠向我身侧。")
            show shiori smile at pos_center with dissolve
            shiori "……夏川くん。今なら、あなたの心の音がすごくはっきり聞こえます。||……夏川同学，此时此刻，我能非常清晰地听见你的心音呢。"
            "提灯の淡い光に照らされながら、栞がそっと俺の袖を握りしめた。||在暖黄灯笼的柔和微光里，栞轻轻扯住我的衣袖，耳尖微红。"
            show shiori blush at pos_center, sprite_shy with dissolve
            shiori "寂しくないんです。むしろ……胸が熱くなるくらい、愛おしい音です。||一点也不寂寞。反而……是暖得让人心口发烫的温柔声音呢。"
            hide shiori with dissolve

        "穂花とりんご飴を分け合って歩く||和穗花分享苹果糖漫步夏祭参道":
            $ add_affection("honoka", 2, "风铃轻响 · 浅羽穗花 +2", "她仰起微红的脸颊，露出初恋般清甜的梨涡笑。")
            show honoka happy at pos_center, sprite_hop with dissolve
            honoka "先輩、このりんご飴すごく甘いですよ！よかったら一口どうぞ♪||前辈，这个苹果糖好甜呀！不介意的话也尝一口吧♪"
            "少し背伸びして差し出された甘い香りと、澄んだ瞳に鼓動が跳ねる。||她微微踮脚递来的香甜气息，和清澈真诚的蜜桃色眼眸让我心头一颤。"
            show honoka blush at pos_center, sprite_shy with dissolve
            honoka "あの、先輩……来年の夏祭りも、また隣を歩けたらいいなって……||那个，前辈……明年的花火夏祭，要是也能走在前辈身边就好了……"
            hide honoka with dissolve

        "凛音と人混みを抜け防波堤へ行く||陪凛音避开人潮去防波堤吹风":
            $ add_affection("rion", 2, "风铃轻响 · 星野凛音 +2", "夜风里，她别过脸悄悄把冰凉的手递了过来。")
            show rion blush at pos_center, sprite_shy with dissolve
            rion "べ、別に二人きりになりたかったわけじゃないのよ？静かなだけ！||才、才不是想跟你独处呢！只是防波堤这边清净一点而已！"
            "そう強がりつつも、凛音は手首の海浪ミサンガを弄りながら小さく笑った。||嘴上还在逞强，凛音却拨弄着手腕的海浪手绳，藏不住嘴角浅笑。"
            show rion smile at pos_center with dissolve
            rion "……でも、今日の浴衣、一番最初に褒めてくれて嬉しかったわ、晴真。||……不过，今天你能第一个夸我的浴衣好看，我真的很开心哦，晴真。"
            hide rion with dissolve

    jump common_ch10


## ============================================================================
## 第 10 章：风铃展前夜的微光与心意确认（1v1 专一纯爱路线锁定）
## ============================================================================

label common_ch10:
    $ current_chapter = "第10章 · 风铃展前夜的微光与心意确认"
    $ reader_anchor("common_ch10")
    $ set_scene_meta("08.20", "夏川家 · 金缮书桌工坊", "星夜")

    scene bg workshop_night with dream_fade
    play music "audio/bgm/bgm_warm_memory.ogg" fadein 1.2

    "八月二十日。自室の机で、俺は星汐の主鈴に使う金継ぎ道具を静かに磨き上げた。||八月二十日夜，我在书桌暖灯下静静擦亮了修复星汐主铃的金缮工具。"
    "七月から始まった濃密な夏を胸に抱き、俺は最後の準備のため花房へ向かった。||怀揣着七月以来沉甸甸的盛夏记忆，我提着工具箱走向海角玻璃花房。"

    $ set_scene_meta("08.20", "海角山丘 · 旧玻璃花房", "星夜")
    scene bg conservatory_night with ocean_dissolve
    play sound "audio/sfx/sfx_door_chime.ogg"
    play music "audio/bgm/bgm_conservatory.ogg" fadein 1.2
    show glass_shimmer_dust

    "いよいよ『真夏の琉璃風鈴展』の本番が目前に迫った星夜。||“盛夏琉璃风铃展”终于迎来了最后冲刺的璀璨星夜。"
    "暖かい灯りに包まれたガラスドームの下、何百もの風鈴が星屑みたいに輝く。||暖黄灯火笼罩的玻璃穹顶下，数百枚修复好的琉璃风铃如星河垂落。"
    "あとは中央に飾られた『星汐の主鈴』が、最後の共鳴を待つばかりだった。||如今，唯有正中央那枚“星汐主铃”，还在静候最后一份真挚共鸣。"

    play sound "audio/sfx/sfx_glass_clink.ogg"
    takumi "よっしゃ、最後の買い出しと展示チェックもひと段落だ！乾杯するぞー！||好耶，最后一批布置和核查也告一段落啦！举起麦茶干杯吧！"

    kotoha "本当に長いようで一瞬だったね！このメンバーで集まれて最高だったよ！||感觉好漫长又像一眨眼呢！能和大家聚在这里真的太棒啦！"

    sosuke "みんな、本当にありがとう。この花房もきっと喜んでいるよ。||孩子们，真的谢谢你们。这座旧玻璃花房，此刻一定也在微笑吧。"

    play music "audio/bgm/bgm_dusk_tender.ogg" fadein 1.2

    show hina smile at pos_left with dissolve
    voice "audio/voice/hina/c10_hina_01.ogg"
    hina "晴真、ここまで一緒に走ってきてくれてありがとう！明日からもよろしくね！||晴真，谢谢你一路陪我跑到今天！从明天开始也要请多关照哦！"

    show shiori smile at pos_center with dissolve
    voice "audio/voice/shiori/c10_shiori_01.ogg"
    shiori "みんなと出会えて、私、この夏のことが心から好きになれました。||能遇见大家，让我第一次发自心底地爱上了这个夏天。"

    hide hina with dissolve
    hide shiori with dissolve

    show honoka smile at pos_left with dissolve
    voice "audio/voice/honoka/c10_honoka_01.ogg"
    honoka "先輩、みなさん……この夏の思い出、押し花みたいにずっと大切にします！||前辈、还有大家……这份盛夏回忆，我会像押花一样永远珍藏的！"

    show rion smile at pos_right with dissolve
    voice "audio/voice/rion/c10_rion_01.ogg"
    rion "ここまで来たんだもの、本番は絶対に大成功させるわよ。……ありがとね。||都一路走到这里了，风铃展绝对要大获成功哦。……谢谢你啦。"

    hide honoka with dissolve
    hide rion with dissolve

    "賑やかな夜食のあと、みんなは『また明日！』と手を振って花房を後にした。||热闹的夜宵结束后，大家挥着手互道“明天见”，陆续走出玻璃花房。"
    "一人残って戸締まりを確認した俺の頭上で、星汐の主鈴がかすかに光った。||独自留下检查门窗的我刚抬起头，星汐主铃竟悄然泛起一抹微光。"

    play sound "audio/sfx/sfx_windchime_magic.ogg"
    play music "audio/bgm/bgm_miracle_epilogue.ogg" fadein 1.4

    "――チリィン……||——叮铃……"
    "その澄んだ響きが胸に届いた瞬間、俺の心の中で一つの想いがはっきり形を結ぶ。||清越微光落入心底的刹那，盘踞在我胸口的真实心意终于无比清晰。"

    if affection["hina"] > 0 and affection["hina"] >= affection["shiori"] and affection["hina"] >= affection["honoka"] and affection["hina"] >= affection["rion"]:
        "（光の中に浮かぶのは、向日葵みたいに眩しい陽菜の笑顔と温かい手だ……）||（微光中浮现最鲜明的，是阳菜如向日葵般耀眼的笑颜与温暖掌心……）"
    elif affection["shiori"] > 0 and affection["shiori"] >= affection["hina"] and affection["shiori"] >= affection["honoka"] and affection["shiori"] >= affection["rion"]:
        "（光の中に浮かぶのは、琉璃より澄んだ栞の瞳とそっと触れた指先だ……）||（微光中浮现最鲜明的，是栞比琉璃更澄澈的双眸与轻触的指尖……）"
    elif affection["honoka"] > 0 and affection["honoka"] >= affection["hina"] and affection["honoka"] >= affection["shiori"] and affection["honoka"] >= affection["rion"]:
        "（光の中に浮かぶのは、白桃色の優しさを湛えた穂花のえくぼと笑顔だ……）||（微光中浮现最鲜明的，是穗花带着白桃般温柔的浅浅梨涡与笑容……）"
    elif affection["rion"] > 0 and affection["rion"] >= affection["hina"] and affection["rion"] >= affection["shiori"] and affection["rion"] >= affection["honoka"]:
        "（光の中に浮かぶのは、強がりながらも誰より優しい凛音の照れた横顔だ……）||（微光中浮现最鲜明的，是嘴硬却比谁都细心温柔的凛音泛红的侧脸……）"
    else:
        "（どの瞬間もかけがえのない夏だった。そして今、俺が本当に手を伸ばしたい人は――）||（每一段时光都如此闪耀，而此刻，我最想奔赴、最想牵住双手的人是——）"

    "この夏の終わりも、その先にある未来も――たった一人、君の隣で迎えたい。||这个夏天的尾声，还有往后的岁岁年年——我只想守在唯一的那个人身旁。"

    menu:
        "潮風の坂道へ、陽菜を追いかける||追向潮风坡道，握住阳菜的手":
            $ active_route = "hina"
            play sound "audio/sfx/sfx_footsteps_wood.ogg"
            "俺は迷わず花房の扉を開け、まだ坂道の先にいる陽菜の背中へ駆け出した。||我毫不犹豫推开花房木门，朝着仍在坡道前方的阳菜奔跑而去。"
            "もう、ただの幼馴染のままじゃいられない――この想いを真っ直ぐ伝えるんだ。||不想再只做你的青梅竹马了——这份心意，我要亲口向你倾诉。"
            jump route_hina_start

        "花房に残り、栞の隣で風鈴を聴く||留在玻璃花房，守在栞的身旁":
            $ active_route = "shiori"
            play sound "audio/sfx/sfx_footsteps_wood.ogg"
            "俺は静かに振り返り、主鈴の下で海風を聴く栞のもとへ歩み寄った。||我轻轻转过身，走向独自站在星汐主铃下静听海风的白露栞。"
            "もう一人で心音を背負わせない――これからは俺がずっと隣で聴いている。||不会再让你独自背负满世界的心音——从今往后，换我一直陪你倾听。"
            jump route_shiori_start

        "月明かりの花壇へ、穂花に会いに行く||走向月色花圃，奔赴穗花的约定":
            $ active_route = "honoka"
            play sound "audio/sfx/sfx_footsteps_wood.ogg"
            "俺は胸ポケットの押し花しおりを確かめ、夜風香る海辺花壇へと足を向けた。||我轻按胸前口袋里的透明押花书签，大步走向晚风轻拂的海滨花圃。"
            "守るだけじゃない、穂花と並んで歩いていきたい――その気持ちを届けよう。||不只想守护你，更想牵着你的手并肩同行——我要把这份真心告诉你。"
            jump route_honoka_start

        "駅への帰り道、凛音を呼び止める||追上归途星光，叫住星野凛音":
            $ active_route = "rion"
            play sound "audio/sfx/sfx_footsteps_wood.ogg"
            "俺は星明かりの坂道を駆け降り、まだ遠くへ行っていない凛音の名を呼んだ。||我跑下星光斑驳的坡道，朝着尚未走远的那个倔强背影大声呼唤。"
            "不器用な優しさを誰より知っている俺だから――今夜こそ素直に伝えたい。||正因为我比任何人都懂你笨拙背后的温柔——今晚，我要直球告诉你。"
            jump route_rion_start
