# Style reference - Geometry Duel

Voices and model lines. Names and terms follow `work/tmp/term_candidates.tsv` until `glossary.md` settles them.

## House rules

- A dialogue box holds four lines of at most 42 characters, 168 in all. Reflow freely; the Japanese line breaks mean nothing.
- Plain ASCII. `...` for ellipses, `!?` for ！？, "..." for 「」, '...' for 『』. A Spirit King inside a quoted letter ('...') takes "...".
- ☆ becomes `~` at the end of the phrase, or nothing. No hearts, no arrows, no accents.
- Honorifics stay, hyphenated: {hero}-san. They are rare: only マリエちゃん (Marie-chan), サラちゃん (Sara-chan), and {hero}さん in the tutorial.
- Western name order: Marie Garnet, Sara Weber, Izuru Mido.
- Stretched or katakana-ized endings (ンだ, 強ェエ, ヤロー) become contractions and slang, not misspelled words. At most one "gonna/gotta" per box.
- Swearing: "damn", "hell", "ass" at most. No f-words. Keep slang timeless late-90s; no internet memes.
- Repeated Japanese gets the same English everywhere. The most frequent repeats:
  - イエッス、楽勝だぜ。 -> `Yesss! Too easy.`
  - うーん……。まだまだ、だな。俺も……。 -> `Hmm... Guess I've still got / a long way to go...`
  - よう、俺と一戦やらないか？ -> `Hey, how about a match with me?`
  - じゃっ、がんばってねーッ！！ -> `Okay, go get 'em!!`
- `/` marks a line break inside the examples below. {hero} and {navi} stand for names the player types in, which can be
  longer than the defaults "Ride" and "Navi"; do not fill the line that contains one.

## Voices

| Speaker | JP markers | English devices | Model |
|---|---|---|---|
| Hero ({hero}, male) | 俺, だぜ, ンだよ, 『はい、そうですか』といられるかよ, 死なすぞ | Contractions, dry sarcasm, short sentences, "Yeah, right". Cocky in duels, evasive about feelings; gets blunt and plain when it matters | 01001H_009 （このまま『はい、そうですか』といられるかよ。ここはバックレるに限るぜ） EN: `(Like I'm gonna sit here and say / 'yes, ma'am'? Time to disappear.)` |
| Marie (female, 17) | なさいよね, じゃない！, のよ, あきれた, ……知らないッ！; soft …… when hurt | Full, tidy sentences; "honestly", "you know"; scolds in complete grammar; no slang, no swearing. Trails off instead of saying what she feels | 01015H_014 良くない！これから行くって言ったのに、黙って出かけちゃうなんてひどいじゃない！ EN: `It is not fine! I told you I was coming / over, and you just walked out on me. / That's awful!` |
| Sara (female, 16) | アンタ, 共犯者, サイテー, ンのよ, だからさ, えへへ | Fast, teasing, lots of questions and exclamations; "hey", "come on", "partner in crime". Jokes hardest when she is hurt | 09006H_024 私はね！何処かのバカが狙われてるとも知らないでバカなジャンク屋の言うことをバカ正直に信じ込んで… EN: `Look! Some idiot with no idea he was a / target idiotically trusted an idiot junk / dealer and dragged his idiot face into / danger like a total idiot, so I...` |
| Navigator, real ({navi}, chapters 02-13, A0) | ハーイ、マスター！, ご・無・沙・汰, よん, ラブラブ☆, なんちって, ウルウル | Bubbly and silly: "Hiii, Master!", stretched words, made-up facts, mock drama that she drops at once. Always calls him Master | 08005W_000 アハハハハハッ！まだまだマスターに挑戦するには百億光年早いってのよねー。……百億光年……あれっ？ EN: `Ahahahaha! You're ten billion light-years / too early to challenge my Master! / ...Ten billion light-years... / Wait, what?` |
| Navigator who is Marie (18014H on, B0) | ご無沙汰。元気してた？, こんにちは, あなた, ちゃんと, dropping マスター | Marie's grammar in a cheerful tone that does not quite fit: caring, slightly motherly, mild scolding. No "Master", except 18014H_002 and 29009H_063 where the Japanese has it. The speaker label stays the navigator's | 22014H_000 こんにちは。元気？ちゃんとご飯食べてる？ EN: `Hello. How are you? / Have you been eating properly?` |
| Navigator, blank (36109) | 欠損しています, インストールし直しますか？ | Flat system messages, no contractions. The contrast hurts, so do not decorate | 36109L_026 ナビゲーションのデータが欠損しています。インストールし直してください。 EN: `Navigation data is missing. / Please reinstall the program.` |
| Tutorial voice ({navi}, TU files) | です/ます, 説明いたします, くださいね | Friendly, polite instructor. "you", present tense, one rule per sentence, terms exactly as in the glossary | TU_800_000 {hero}さんこんにちわ。ナビゲーターの{navi}です。 EN: `Hello, {hero}-san. / I'm {navi}, your navigator.` |
| Izuru (male, 18) | 貴様, 俺, フン, 話にならんな, 叩き潰す | Cold, exact, few contractions, no slang. Contempt through brevity. 貴様 has no word of its own: use a hard "you" | 35010S_005 前にも言ったな。俺の邪魔をするヤツはたたき潰すまでだと。ヤツはティンティン社の手先だ。 EN: `I told you before. I crush anyone / who gets in my way. / That boy is Ting Ting's pawn.` |
| God (神, a boy) | 僕, だよ, でしょう？, のにな, いやだ | A bright, polite, spoiled child. Simple words, no malice, which makes it eerie. In 99000T: smug child genius | 27114K_000 もう終わり？もう少し楽しませてくれると思ったのにな……。 EN: `Is it over already? And I thought / you'd be fun for a little longer...` |
| Dr. Misaki (male) | 私, くれたまえ, ねばならない, のだ | Formal, weary, scientific. Full sentences, "I must", "you see". Guilt without melodrama | 29009H_094 マリエが持ち去った『精霊王』を君に託そう。君は、残りの一枚を探してくれたまえ。 EN: `I entrust to you the 'Spirit King' that / Marie took away. / I need you to find the last one.` |
| Dornan (male, 48) | クソガキ, じゃねえか, 若いってのは…, 独言だ | Tired cop drawl: "kid", "punk", understatement, sighs. Threats sound like advice and the other way round | 31002H_013 んん？今のは独言だ。年を取ると多くなるんだよ……。お前も気をつけな。 EN: `Hm? Just talking to myself. / Happens a lot when you get old... / Watch out for it, kid.` |
| Zoffy (male) | だぜ, お前ねえ, ククク, ぶっ飛ばす | Relaxed best friend. Teases with a straight face; the wisest of them, so give him the clean, firm lines | 15013H_019 ああ。行かなかったらぶっ飛ばすところだ。 EN: `Good. If you'd said no, / I'd have knocked you flat.` |
| Keebe (male) | カーッ！！, むかつく, 強ェエ, ヤロー, ギャハハハ | Loud hothead: "Gaaah", "damn", "that jerk", threats nobody believes. Big laughs | 02016H_000 カーッ！！むかつく！ったく、ふざけンじゃねーよ！ EN: `Gaaah!! That pisses me off! / You've gotta be kidding me!` |
| Tony (male, junk shop) | クックックッ, 兄ちゃん, 上モノ, だあ！？ | Every line starts or ends with "Heh heh heh". Oily salesman, "pal", threats with a smile | 08005H_004 『精霊王』だあ！？クックックッ、兄ちゃん、あれはやめておいたほうがいいぜえ！ EN: `The 'Spirit King'!? / Heh heh heh. Trust me, pal, / you don't want that one!` |
| YOYO (male, info broker) | ハッハーッ！, ＹＯ, だぜィ, レア中のレア | Radio DJ patter: "HA-HAAA!", "YO!", clipped slogans, "baby". Drops it when the news is serious | 20007H_000 ハッハーッ！金のないヤツはお断りだぜィ！正確かつスピーディー！ＹＯＹＯの情報屋になにか用かい？ EN: `HA-HAAA! No cash, no service, baby! / Fast and accurate! So what can / YOYO's info shop do for you?` |
| Barkeep (マスター, male) | お前, ンだよ, 〜になるなよ, 説教 | Gruff uncle: scolds, grumbles, helps anyway. The hero calls him "barkeep", never "Master" | 17012S_006 手際がいい、とか、気が利いてるね、ぐらい言えないのか？お世辞のひとつも言えないようじゃ、苦労するよ。世間に出てからさ。 EN: `Can't you say 'smooth work' or 'how / thoughtful'? If you can't manage one / compliment, you'll have a hard time / out in the real world.` |
| Hostess (コンパニオン, female) | いらっしゃいませ, ございます, お断りします | Seamless corporate courtesy, also when she turns him down | 01003S_000 いらっしゃいませ。世界中と対戦可能！アミューズメントクラブ・シックボーイへようこそ！ EN: `Welcome! Duel the whole world! / Welcome to the amusement club / Sick Boy!` |
| Shopkeeper (junk shop menu, ADV file) | 何でぇ、冷やかしかよ, だぜ, マジかよ | Tony's trade voice in short form: blunt, two or three words, sales pitch with a shrug | ADV_800C6D64 何でぇ、冷やかしかよ。 EN: `What, just looking?` |
| Vending machine (GM自動販売機) | お買いあげ有り難うございました | Recorded politeness, no personality | ADV_800C6CCC お買いあげ有り難うございました。 EN: `Thank you for your purchase.` |
| Thug (チンピラ, male) | テメェ, ってのは？, 大人しく…返しな | Low, slow threats; short words | 08012S_007 ……サラって女、知らねぇか？ EN: `...You seen a girl named Sara?` |
| Detective (刑事); man in the coat | ドーナン警部、ちょっと！; …………。 | One line of brisk routine; the man in the coat only stays silent (`......`) | 13002H_056 ドーナン警部、ちょっと！ EN: `Inspector Dornan, a moment!` |
| Ting Ting notices, news | ご案内差し上げます, 奮ってご参加ください | Press-release English: passive, smooth, says nothing | 29001S_002 現在、回線復旧中につき、開催を見合わせております。再開の日程が決まり次第、改めてご案内差し上げます。 EN: `Our lines are being restored, and the / event is on hold. A new schedule will / be announced as soon as it is set.` |
| Rookie Joe (ジョウ, male) | まだ初心者なんだ, けどな, ナシだぜ | Easygoing beginner; modest first, pleased with himself when he wins | 05014L_002 ちょろいぜ。初心者でも勝てるもんだな。 EN: `Piece of cake. / Guess even a rookie can win.` |
| Stuck-Up Mei (メイ, female) | あら, わねえ, なさいよ, 場違いなのよ | Bored rich-girl tone: "Oh?", "how dull"; shrill when she loses | 20014L_002 やる気がないんだったら、さっさと帰りなさいよ。場違いなのよ。 EN: `If you're not even going to try, / just go home. You don't belong here.` |
| Butch the Regular (ブッチ, male) | 君, 僕, なんだってね (06014); あんた, 俺, だぜ (30014, bonus) | Smooth and condescending; from chapter 30 more star-struck and rough. In the bonus duels: game-show host, "BONUS!" | 06014H_001 君はこの店の常連では一番強いんだってね。喜んで挑戦させてもらうよ。 EN: `I hear you're the best of the regulars / here. I'd be delighted to take you on.` |
| Haughty Cyril (シリル, male) | 自信ありげじゃないか, これが実力の差, 俺って強いはずなのに | Self-satisfied; blames luck. More plaintive in chapter 22 | 06015W_002 ……これは運だ。俺に運がなかっただけさ！ EN: `...That was luck. / I just didn't have any!` |
| Wired Wallace (ウォレス, male) | 貴様できるな, 熱いハート, フフフッ, 君の瞳に乾杯！ | Overwrought hero of his own film; purple phrases said in earnest | 07015H_003 さあ、始めよう！俺の熱いハートが冷めないうちに！ EN: `Come, let us begin! / Before my burning heart grows cold!` |
| Cool Buzz (バズ, male) | よう, やるねえアンタ, カノジョかい？; ムキーッ, 俺様 (25014) | Laid-back in chapter 13; the cool act bursts into a cartoon-villain tantrum in chapter 25 | 25014H_002 ムキーッ、この俺様をザコ呼ばわりするとは、なんて生意気なヤツ！思い知らせてくれるわ！ EN: `GRRR! You dare call ME small fry!? / You insolent little punk! / I'll make you regret it!` |
| Multi-Tactic Wang (ワン, male) | えへへ, 勝っちゃった, ……負けちゃった | Shy kid; tiny sentences | 18014L_002 えへへ、勝っちゃった。 EN: `Hee hee... I won.` |
| Steady Zack (ザック, male) | 君, 僕, かも知れない, 無謀なんじゃないか | Sensible, fair, hedges everything | 19014W_001 なかなかやるね。君ならいい線まで行くンじゃないかな。 EN: `Not bad at all. / I'd say you could go pretty far.` |
| Well-Bred Marco (マルコ, male) | じゃありませんか in every line, あなた | Fussy politeness ending in tags: "are you not?", "is it not?" | 20015L_002 なんだ、あなた。たいしたことないじゃありませんか。 EN: `Well, well. You are really nothing / special, are you?` |
| Cocky Zorg (ゾーグ, male) | ハハハ, 私, この私が, 願い下げだよ | Pompous collector: "my good man", "Ha ha ha", panics when it gets serious | 10014S_005 ハハハ、君は何を賭けると言うんだい。私の『精霊王』と張り合おうというんだ。クズなＧＭだったら願い下げだよ。 EN: `Ha ha ha! And what will you stake? / It has to rival my 'Spirit King.' / I won't stoop to playing for junk.` |
| Unmotivated Emi (エミ, female) | あら、また？, えー、またなの？, ええ、良いけど | Lukewarm: "Oh, again?", "Sure, I guess." Never excited | A0001T_002 えー、またなの？私の賭けるＧＭは… EN: `Ugh, again? / The GM I'm betting is...` |
| Big Bro Bob (ボブ, male) | 腰抜けが, このザマ, 野郎だ, 覚悟はいいな？ | Gang boss talking to underlings; growls, rhetorical questions | A0002L_002 なんだ、このザマは？俺がヘマしろと言ったか？ EN: `What kind of a showing was that? / Did I tell you to screw up?` |
| GM Maniac Corky (コーキー, female) | 最新ＧＭセット, 最強デッキの試験, フフン, わ | Precocious know-it-all kid; talks gear, looks down on yours | A0003L_002 その程度のショボいデッキじゃ、話にならないわ。 EN: `With a crummy deck like that, / you're not even worth my time.` |
| Wannabe-Pro Al (アル, male) | 僕, 出直して来るんだね, 怖じ気づいたのかい？, マグレ | Nasal superiority, "my friend"; excuses for every loss | A0004W_002 マグレで勝ったくらいで、いい気にならないことだね。 EN: `Don't let one lucky win / go to your head.` |
| Sexy Mika (ミカ, female) | 坊や, かしら, 下さる？, お手並み拝見 | Purring, unhurried, elegant; innuendo stays in the tone | A0005L_002 坊や、これでおしまい？ EN: `Is that all you've got, little boy?` |
| Half-Cracked Gio (ジオ, male) | 俺様ってステキ, っつーか, いっただっきまーす, mangled idioms | Stream of consciousness: changes register in mid-sentence, fuses proverbs, ends in business jargon | A0006L_002 んー、俺様ってステキかつラブラブではありませんか？　っつーコトで、さっくりパクっとＧＭ頂きますんで。支払いは月末締めの翌月末払いな。 EN: `Mmm, am I not both gorgeous and lovable? / Sooo, I'll just gobble up that GM. / Billing closes at the end of the month, / payment due the month after.` |

## More model lines

1. 01015H_016 (Marie), then 01015H_019 (Zoffy mimicking her)
   - JP: とにかく、今から行くから！今度こそ、ぜぇったい動かないでよね！！ // ぜぇったい動かないでよねぇ☆
   - EN: `Anyway, I'm coming over right now! / And this time, do NOT move one inch!!`
   - EN: `Do NOT move one inch~`
2. 09006H_025 (Sara; the second half of the バカ speech)
   - JP: そのバカをバカみたいに助けただけだよ！
   - EN: `...so I went and saved that idiot / like an even bigger idiot!`
3. 10014W_003 (hero, showing off with a pop-chart phrase)
   - JP: 赤マル急上昇中のＧＭデュエリストって所かな。チェックしておいたほうがいいよ。
   - EN: `Just a GM duelist shooting up the charts / with a bullet. / You'd better keep an eye on me.`
4. 13002H_052 (Dornan: cruel, calm)
   - JP: 喜んでお前の行き先を教えてくれた……。
   - EN: `She was happy to tell us / where to find you...`
5. 14002H_004 (Marie's letter)
   - JP: 『黙って立ち去ることを許してください。これ以上、あなたの側に居られません。迷惑ばかりかけてごめんなさい』
   - EN: `'Please forgive me for leaving without a / word. I can't stay by your side any / longer. I'm sorry for all the trouble / I've caused you.'`
6. 14002H_023 and _025 (Sara, hurt, acting tough)
   - JP: ま、これで奇麗な体になったわけだし、共犯生活も終わりってわけよね！ // バイバイ。もう二度と逢わない。
   - EN: `Well, our records are clean now, so I / guess that's it for partners in crime!`
   - EN: `Bye-bye. / You won't see me again.`
7. 18014H_002 (the navigator breaks off; the first line that is really Marie)
   - JP: ハーイ！マスター。ご・無・沙……
   - EN: `Hiii! Master! Long. Time. No...`
8. 25014K_018 (Izuru explaining)
   - JP: コンピューターネットワークが万能のこの社会において、『精霊王』は世界を思うがままに操る無敵のツールなのさ。
   - EN: `Networks run everything in this society. / The 'Spirit King' is an invincible tool / for bending the whole world to your will.`
9. 29009H_044 (hero, outraged)
   - JP: 廃棄って……クローンだって人間だろ！ゴミやガラクタじゃないンだぜ！
   - EN: `Disposed of...? Clones are people too! / They're not trash! They're not scrap!`
10. 29009H_079 (Marie through the navigator)
    - JP: 私、あなたの側には居られない。だって私、人間じゃないもの！コンピューターウィルスを作るために生まれたクローンなんだもの！
    - EN: `I can't stay by your side. / I'm not even human! I'm just a clone, / born to make a computer virus!`
11. 30014H_009 and _010 (comedy after the drama)
    - JP: でも……ベッドの下のエッチな本は捨ててよね。 // ……何故知ってるそれを。
    - EN: `But... do throw out those dirty / magazines under your bed.`
    - EN: `...And you know about those how?`
12. 32005S_009 to _011 (Sara, then the hero)
    - JP: 損得で動いてんじゃないの！ // ……アンタのこと、信じてるから。 // プレッシャー……。
    - EN: `This isn't about what I get out of it!`
    - EN: `...It's because I believe in you.`
    - EN: `No pressure...`
13. 36008S_014 (Sara, hiding that her heart is breaking)
    - JP: ……は / ……なんだ。 / 言えるじゃない。 / 言えるじゃない、ハッキリと！
    - EN: `...Ha. / ...See? / You can say it. / You can say it straight out!`
14. 36109W_032 and _033 (the confession; nothing clever)
    - JP: 俺、ずっとマリエが好きだったんだって！ // 俺はお前が好きだ……だから、戻ってきてくれ！
    - EN: `That I've been in love with you, Marie, / all along!`
    - EN: `I love you... / So please, come back to me!`
15. 36109W_048 (narration in the epilogue)
    - JP: （ドーナンのことだ。こうなることを予想していたんだろう。食えないヤツだ）
    - EN: `(Knowing Dornan, he saw all of this / coming. That sly old fox.)`
16. A0006W_002 (Gio's fused proverb)
    - JP: あれ？壊れてんじゃないの、この機械。もしくは俺の頭。あるいはあんたのインチキの可能性もなきにしもあらずんば虎児を得ず。
    - EN: `Huh? Is this machine broken? Or is it my / head? Then again, one can't rule out / that you cheated, nothing gained.`
17. TU_820_033 (tutorial: 防御)
    - JP: 味方のアクティブＧＭが攻撃された際に、ダメージを肩代わりする機能です。インターセプトフェイズで使用します。
    - EN: `When one of your Active GMs is attacked, / this GM takes the damage in its place. / Used in the Intercept Phase.`
18. 99000T_031 (God, about his dream)
    - JP: 青汁の一気飲み。聞くところによると、涙が出るほどマズいらしい。今の僕には想像もつかない感覚。今から楽しみだなあ……。
    - EN: `Chugging aojiru, that green veggie juice. / It's so foul it makes you cry, they say. / I can't even imagine such a feeling. / I just can't wait...`

### A corrected line

16006H_011, Sara to herself after agreeing to help him again: 仕方ないわよ。惚れた弱み……。

- Flat draft EN: `It can't be helped. / It is the weakness of having fallen / in love...`
- Better EN: `What can you do? / That's what I get for falling for him...`
- Why: "it can't be helped" and "the weakness of" are dictionary English that no sixteen-year-old says. 惚れた弱み means that the one in love
  always gives in; the better line says that in her own rueful voice, and "him" keeps it an aside that he does not hear.
