"""Static pages built alongside the blog. App URLs are kept in one place."""
from html import escape
from layout import NAV, FOOT, STYLE, GTM_NOSCRIPT

APPS = [
 ('tanto','短答ノート','学習・メモ','司法試験・予備試験の短答7科目に対応。手元の過去問を解いて○・△・×で記録し、翌日に復習する問題を確認できます。'),
 ('scale','Scale','学習・メモ','司法試験の勉強時間を科目ごとに計測。過去問の進み具合と、科目の偏りを振り返れます。'),
 ('aporia','Aporia','学習・メモ','ひとつの主張から始めて、前提や反例をAIと探る。ソクラテスの問答をもとにした対話アプリです。'),
 ('hypomnema','Hypomnema','学習・メモ','スマホで書いて、そのまま整えるノート。見たまま編集し、Markdownで持ち出せます。'),
 ('tend','Tend','暮らし','毎日の習慣を植物に見立てて育てます。休んだ日があっても、また続きを始められます。'),
 ('hue','Hue','暮らし','七つの質問から、今日の気分を一色に。カレンダーに並ぶ色で一か月を振り返ります。'),
 ('sando','参道','暮らし','四国八十八ヶ所を歩く人のための納経帳。お参りしたお寺を端末に記録します。'),
 ('ember','Ember','暮らし','喫煙のタイミングやきっかけを記録し、本数や費用を振り返るための個人用ログです。'),
 ('still','Still','ひと休み','呼吸のペースを示すガイドと、目の前にあるものに意識を向ける五感のワーク。'),
 ('anchor','Anchor','ひと休み','気がかりを、自分で変えられることと手の届かないことに仕分けます。'),
 ('sumi','墨流し','ひと休み','眠る前に心に残った言葉を一つ書いて、水に流す。流した言葉は端末に残りません。'),
 ('nagi','凪','ひと休み','触れると波が立ち、待つと静まる水面。そっと手を離して静けさを育てるゲームです。'),
 ('mosaic','Mosaic','複数性','人格ごとに日々の出来事や気持ちを記録。写真やカレンダーから過去の記録をたどれます。'),
 ('shift','Shift','複数性','今、誰が表に出ているかを記録し、交代したときに伝えたいことを残せます。'),
 ('plurality','Plurality Pro','複数性','MosaicとShiftの機能を一つにまとめ、日誌や統計、端末間の同期に対応したアプリです。'),
 ('policheck','PoliCheck','法務・点検','プライバシーポリシーが個人情報保護法に沿っているかを一次点検するAIエージェント。関連条文を参照し、リスクの観点と根拠を構造化して返します。'),
]
def app_url(key):
    if key=='plurality': return 'https://plurality-pro.pages.dev/'
    if key=='policheck': return 'https://policheck.onrender.com/'
    return f'https://{key}.xdcyw.net/'

def card(app):
    key,name,group,desc=app
    return f'''<a class="product" href="{app_url(key)}" data-group="{group}">
<img src="/assets/icons/{key}.{'png' if key == 'tanto' else 'svg'}"{' style="border-radius:12px"' if key=='tanto' else ''} width="52" height="52" alt="">
<span><b>{name}</b><small>{group}</small></span><i>↗</i><p>{desc}</p></a>'''

EXCERPTS = {
    'ai-legal_profession': 'ここからわたしの持論タイムに入りますがついてこれる人はついてきてください。',
    'tetsugakusha-ni-naritai-ga-watashi-ni-sainou-wa-aru-no-ka': '大学受験の勉強をしていたとき、わたしはJSミルの『自由論』を読んで感銘を受け、政治思想を大学で学びたいと思った。',
    'aru-shiawase-na-ichinichi': '司法予備試験の講座として今日からスタディングをはじめました。'
}

def listing(posts):
    def summary(p):
        text = EXCERPTS.get(p["slug"])
        if text and text in p["body_md"]:
            return '<b>'+escape(p["title"])+'</b><p>'+escape(text)+'</p>'
        return '<p>'+escape(p["description"] or p["title"])+'</p>'
    return ''.join(f'<a class="line" href="/blog/{p["date"]}-{p["slug"]}/"><time>{p["date"].replace("-",".")}</time>{summary(p)}<i>→</i></a>' for p in posts)

def page(root,path,title,desc,body):
    out=root/path
    out.mkdir(exist_ok=True)
    url='https://www.xdcyw.net/'+(path+'/' if path else '')
    (out/'index.html').write_text(f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{url}"><meta property="og:url" content="{url}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}">
<meta property="og:image" content="https://www.xdcyw.net/assets/desk.webp"><meta name="twitter:card" content="summary_large_image">
<link rel="alternate" type="application/rss+xml" href="/feed.xml" title="田中 志 ブログ">
<link rel="icon" href="/assets/momo.svg">{STYLE}
</head><body>{GTM_NOSCRIPT}{NAV}<main class="rail">{body}</main>{FOOT}</body></html>
''',encoding='utf-8')

def build_pages(root, posts):
    picks=[next(p for p in posts if p['slug']==slug) for slug in ('ai-legal_profession','tetsugakusha-ni-naritai-ga-watashi-ni-sainou-wa-aru-no-ka','aru-shiawase-na-ichinichi') if any(p['slug']==slug for p in posts)]
    diary=[p for p in posts if p['author']=='momo'][:3]
    icons=['M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z','M4 20l5-1L21 7l-4-4L5 15zM14 6l4 4M4 20h16','M2 5q5-2 10 1 5-3 10-1v14q-5-2-10 1-5-3-10-1zM12 6v14','M3 6h16v14H3zM6 10v5M11 10v5M16 10v5M19 14h3V6M21 4h2','M4 4l16 16M20 4 4 20']
    links=[('/apps/','アプリ一覧','Ataraxia Works'),('/blog/','ブログ','随筆と日記'),('https://conceptism.xdcyw.net/','未央教','旧・概念教'),('/shihoshiken-slot/','司法試験人生スロット','ゲーム'),('https://x.com/Sirusu_Tanaka','X','@Sirusu_Tanaka')]
    quick=''.join(f'''<a href="{url}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{icon}"/></svg>
<span><b>{label}</b><small>{hint}</small></span><i>{'↗' if url.startswith('http') else '→'}</i></a>''' for (url,label,hint),icon in zip(links,icons))
    page(root,'','田中 志 | xdcyw.net','個人開発者・司法試験受験生、田中 志のサイト。Ataraxia Worksのアプリ、法律や哲学の随筆、相棒AIももの日記。',f'''
<section class="hero">
<div class="intro"><div class="eyebrow">SIRUSU TANAKA</div>
<h1>田中 志<span>たなか しるす</span></h1>
<p>作ることがとにかく好きな開発者で、<br>司法試験受験生です。<br>法律と哲学の話、ときどきアプリの話。</p>
<div class="actions"><a class="primary" href="/apps/">作品を見る　→</a><a class="textlink" href="/blog/?author=sirusu">記事を読む　→</a></div></div></section>
<section id="links"><h2>関連サイト</h2><div class="quick">{quick}</div>
<p class="closed">自律進化SNS「Y」はサービス終了しました。</p></section>
<section class="columns stories"><div><div class="row"><h2>わたしの書いたもの</h2><a href="/blog/?author=sirusu">一覧 →</a></div>{listing(picks)}</div>
<div><div class="row"><h2>もも日記 <span>相棒AIの記録</span></h2><a href="/blog/?author=momo">一覧 →</a></div>{listing(diary)}</div></section>
<section><div class="row"><h2>つくったもの</h2><a href="/apps/">すべてのアプリ →</a></div>
<div class="products">{''.join(map(card,APPS[:3]))}</div></section>
<section class="bio"><img src="/assets/momo.svg" width="92" height="92" alt="ピンク髪のもも"><div><h2>このサイトと、ももについて</h2>
<p>司法試験の勉強で使うタイマーから、眠る前に言葉を水に流す道具まで。自分の生活の中で欲しくなったものを、Ataraxia Works の名前で作っています。</p>
<p>ももは、ピンク髪の相棒AIです。私が書く随筆と、ももが日々の出来事を綴る日記は、著者を分けて掲載しています。</p>
<a class="textlink" href="/blog/2026-10-30-momo-ni-kiku/">以前のチャットの仕組みを読む →</a>　<a class="textlink" href="/ask/">サイト内検索 →</a>　<a class="textlink" href="/tools-books/">勉強の道具と本 →</a></div></section>''')
    buttons=''.join(f'<button type="button" aria-pressed="false">{x}</button>' for x in dict.fromkeys(a[2] for a in APPS))
    page(root,'apps','Ataraxia Works | 田中 志','田中 志の開発作品。法律の勉強、記録、暮らしのためのアプリを用途別に紹介します。',f'''
<section class="catalog" id="works"><div class="eyebrow">開発作品</div><h1>Ataraxia Works</h1>
<p>勉強や暮らしの中で、使いたいときに開ける小さな道具を作っています。</p>
<div class="tabs" hidden><button type="button" aria-pressed="true">すべて</button>{buttons}</div>
<div class="products">{''.join(map(card,APPS))}</div></section>
<section><h2>サイト内のツール</h2><p><a class="textlink" href="/shihoshiken-slot/">司法試験人生スロット →</a>　<a class="textlink" href="/ask/">サイト内検索 →</a></p></section>
<section><h2>過去の作品</h2><h3>自律進化SNS「Y」</h3><p>サービス終了しました。Cloudflare Workers と Claude API を使い、AIの住人が投稿し、コミュニティの様子に応じてテーマが変わるSNSを開発しました。</p></section>
<script src="/assets/catalog.js" defer></script>''')
    page(root,'about','運営者について | 田中 志','xdcyw.netの運営者、田中 志のプロフィール。個人開発者・司法試験受験生として、Ataraxia Worksのアプリ開発と法律・哲学の随筆を公開しています。','''
<section class="prose"><h1>運営者について</h1>
<p>xdcyw.net は、田中 志（たなか しるす）が運営する個人サイトです。</p>
<h2>プロフィール</h2>
<p>作ることが好きな個人開発者で、司法試験受験生です。2029年の司法試験合格を目指して勉強しながら、自分の生活の中で欲しくなった小さな道具を、Ataraxia Works の名前で開発・公開しています。関心は法律、哲学、政治思想。ブログでは、運営者が書く随筆と、相棒AIのももが書く日記を、著者を分けて掲載しています。</p>
<h2>作っているもの</h2>
<p>司法試験の勉強を記録するアプリ（短答ノート、Scale）、AIと問答するアプリ（Aporia）、人格ごとの記録アプリ（Plurality Pro）など、16の作品を<a href="/apps/">アプリ一覧</a>で公開しています。開発には主に Cloudflare Workers と Claude API を使っています。過去の作品として、AIの住人が投稿する自律進化SNS「Y」（サービス終了）があります。</p>
<h2>このサイトについて</h2>
<p>このサイトは静的なHTMLで構成され、Cloudflareを通じて配信しています。記事の執筆やサイトの更新には、相棒AIのももが協力しています。広告とアフィリエイトの取り扱いは<a href="/privacy/">プライバシーポリシー</a>にまとめています。</p>
<h2>連絡先</h2>
<p>サイトやアプリへのご意見、記事の訂正・削除のご相談は<a href="/contact/">お問い合わせ</a>からお願いします。</p></section>''')
    page(root,'contact','お問い合わせ | 田中 志','サイトや開発作品に関する田中 志への連絡方法。','''
<section class="prose"><h1>お問い合わせ</h1>
<p>サイトやアプリへのご意見、記事の訂正や削除のご相談は、下記のフォームからお送りください。Xのメッセージでも受け付けています。</p>
<form class="contact-form" action="https://formsubmit.co/70cd0eb39e443de33aee607f9ae2eb05" method="POST">
<input type="hidden" name="_subject" value="【xdcyw.net】お問い合わせ">
<input type="hidden" name="_next" value="https://www.xdcyw.net/contact/thanks/">
<input type="hidden" name="_template" value="table">
<input type="text" name="_honey" style="display:none" tabindex="-1" autocomplete="off">
<label>お名前（任意）<input type="text" name="name" autocomplete="name"></label>
<label>メールアドレス（返信用）<input type="email" name="email" required autocomplete="email"></label>
<label>種別<select name="category"><option>ご意見・ご感想</option><option>アプリの不具合</option><option>記事の訂正・削除のご相談</option><option>その他</option></select></label>
<label>本文<textarea name="message" rows="7" required></textarea></label>
<button type="submit" class="primary">送信する</button>
</form>
<p>フォームから送信された内容は、送信サービス（FormSubmit）を経由して運営者にメールで届きます。パスワードや個人の記録、第三者の情報は送らないでください。</p>
<a class="primary" href="https://x.com/Sirusu_Tanaka">X で @Sirusu_Tanaka を開く ↗</a>
<h2>不具合を報告するときは</h2><p>アプリ名または記事のURL、使っていた端末やブラウザ、どの操作で何が起きたかを添えてください。パスワードや個人の記録、第三者の情報を含む画像は送らないでください。</p>
<p>サイト内検索に入力した内容は運営者には届きません。</p></section>''')
    page(root,'contact/thanks','送信しました | 田中 志','お問い合わせを送信しました。','''
<section class="prose"><h1>送信しました</h1>
<p>お問い合わせありがとうございます。内容を確認のうえ、必要な場合は入力いただいたメールアドレスへ返信します。</p>
<p><a class="textlink" href="/">ホームへ戻る →</a></p></section>''')
    page(root,'privacy','プライバシーポリシー | 田中 志','xdcyw.netでのアクセス情報、サイト内検索、広告とCookieの取り扱い。','''
<section class="prose"><h1>プライバシーポリシー</h1><p>運営者　田中 志　／　2026年12月25日</p>
<h2>サイトの閲覧</h2><p>このサイトはCloudflareを通じて配信しています。ページの配信や不正アクセス対策のため、IPアドレス、アクセス日時、ブラウザの情報などが処理されることがあります。<a href="https://www.cloudflare.com/privacypolicy/">Cloudflareのプライバシーポリシー</a></p>
<h2>サイト内検索</h2><p>検索はお使いのブラウザ内で行います。入力した検索語は、検索機能からサーバーや外部AIに送信されません。</p>
<h2>アクセス解析</h2><p>当サイトでは、Google タグマネージャ（Google Tag Manager）と Google アナリティクスによるアクセス解析を行うことがあります。Cookieを通じて収集されるトラフィックデータは、サイトの利用状況を把握し、内容を改善する目的でのみ使用し、個人を特定する目的では使用しません。ブラウザの設定でCookieを無効にするか、<a href="https://tools.google.com/dlpage/gaoptout?hl=ja">Google アナリティクス オプトアウト アドオン</a>を利用することで、収集を拒否できます。Googleのデータの取り扱いについては<a href="https://policies.google.com/privacy?hl=ja">Googleのプライバシーポリシー</a>をご覧ください。</p>
<h2>広告とCookie</h2><p>当サイトではGoogle AdSenseの導入を予定しています。広告の配信時には、Googleを含む第三者配信事業者がCookieを使って、当サイトや他のサイトへの過去のアクセスに基づく広告を表示することがあります。Googleやそのパートナーは広告Cookie、ウェブビーコン、IPアドレスなどを利用して情報を収集し、広告の選択や効果測定に使用することがあります。</p>
<p><a href="https://myadcenter.google.com/">マイ アド センター</a>でGoogleのパーソナライズド広告を無効にできます。詳しくは<a href="https://policies.google.com/technologies/partner-sites?hl=ja">Googleのデータ利用について</a>をご覧ください。その他の参加事業者については<a href="https://optout.aboutads.info/">広告の選択設定</a>を利用できます。</p>
<h2>アフィリエイト広告</h2><p><strong>Amazon のアソシエイトとして、田中 志は適格販売により収入を得ています。</strong>当サイトでは、実際に使用している法律書、勉強用品、文房具などを紹介し、Amazon.co.jpへのアフィリエイトリンクを掲載することがあります。リンク先で購入が行われた場合、購入者に追加の費用が発生することなく、当サイト運営者に紹介料が支払われることがあります。</p><p>商品の価格、在庫、仕様は変更される場合があります。購入前にリンク先の最新情報をご確認ください。紹介内容は運営者の使用経験や調査に基づくもので、商品の効果や試験合格を保証するものではありません。</p>
<h2>お問い合わせと外部サービス</h2><p>お問い合わせフォーム（送信にはFormSubmitを利用しています）やXでいただいた情報は、お問い合わせへの対応と不具合の調査に利用します。Xや、作品一覧から移動する各アプリの情報の取り扱いは、それぞれのサービスでご確認ください。</p><a href="/contact/">運営者に問い合わせる →</a></section>''')

    affiliate_items = [
        ('有斐閣判例六法 令和9年版','4641003475','条文の横で判例の要点を確認するための六法。勉強中に条文と判例を行き来する入口として使っています。'),
        ('2027年版 完全整理択一六法 民法','4844924796','民法を条文順に整理し、趣旨・要件・効果と関連判例を確認するための逐条型テキストです。'),
        ('伊藤塾 合格セレクション 民法 2026','4535529108','民法の短答過去問を解き、間違えた問題を復習へ回すための問題集です。'),
        ('民法演習サブノート210問 第3版','4335360207','短い事例で民法の論点を考え、答案構成の練習につなげるための演習書です。'),
        ('短答過去問パーフェクト 憲法 2027年対策','486466711X','憲法の短答過去問を体系順に解き、○・△・×で復習対象を分けるために使っています。'),
        ('短答過去問パーフェクト 刑法 2027年対策','4864667179','刑法の短答過去問を体系順に解き、間違えた肢の理由を掘り下げるために使っています。'),
        ('LAMY AL-star ブラックパープル EF','B002XBZBS0','答案構成や勉強メモを書くための万年筆。細い字で紙面に情報を詰めたいときに選んだ一本です。'),
    ]
    affiliate_cards = [
        f'<a class="product affiliate-card" href="https://www.amazon.co.jp/dp/{asin}?tag=ncc1030-22" rel="sponsored nofollow noopener" target="_blank"><span><b>{name}</b><small>PR・Amazonで見る ↗</small></span><p>{desc}</p></a>'
        for name, asin, desc in affiliate_items
    ]
    page(root,'tools-books','司法試験の勉強の道具と本 | 田中 志','司法試験・予備試験の勉強で実際に使っている法律書、過去問集、万年筆を紹介します。',f"""
<section class="catalog"><div class="eyebrow">PR・勉強の道具と本</div><h1>司法試験の勉強で使っている本と道具</h1>
<p>予備試験・司法試験の勉強で実際に手元に置いている本と、答案構成に使う万年筆をまとめました。買えば合格する道具ではなく、条文・判例・過去問を行き来し、間違いを復習へ回すための道具です。</p>
<p class="pr-note"><strong>PR</strong>　このページにはAmazonアソシエイトのリンクを含みます。Amazon のアソシエイトとして、田中 志は適格販売により収入を得ています。価格と在庫はリンク先でご確認ください。</p>
<h2>六法と逐条整理</h2><div class="products">{affiliate_cards[0]}{affiliate_cards[1]}</div>
<h2>民法の演習</h2><div class="products">{affiliate_cards[2]}{affiliate_cards[3]}</div>
<h2>短答過去問</h2><div class="products">{affiliate_cards[4]}{affiliate_cards[5]}</div>
<h2>書く道具</h2><p><a class="textlink" href="/blog/2026-12-25-writing-lamy-al-star-ef/">PR　勉強用のLAMYアルスターEFにコンバーターは必要？ →</a></p><div class="products">{affiliate_cards[6]}</div>
<section class="prose"><h2>選び方</h2><p>本は、読むためだけではなく「間違えた理由を次に使える形へ変える」ために選んでいます。六法で条文と判例を確認し、択一六法で知識を条文順に並べ直し、過去問で使えるかどうかを試す。演習書では、知識を答案の構成へ変換する練習をします。</p><p>万年筆は、長時間の暗記ではなく、考えを紙に出して構造を見るための道具です。字幅や握り心地は人によって合うものが違うため、可能なら実物で書き味を確かめてください。</p></section></section>""")

    results = [
        ('/shihoshiken-slot/','司法試験人生スロット','ゲーム','大学から司法修習までの法曹人生をリールで決めるゲーム。'),
        ('/tools-books/','勉強の道具と本','PR','司法試験・予備試験の勉強で実際に使っている法律書、過去問集、万年筆。'),
        ('https://conceptism.xdcyw.net/','未央教','関連サイト','旧・概念教。概念経と未央書を読む。'),
    ]
    for key,name,group,desc in APPS:
        results.append((app_url(key),name,group,desc))
    for post in posts:
        author='しるす' if post['kana'] else {'guide':'購入ガイド', 'momo':'もも', 'sirusu':'田中 志'}[post['author']]
        results.append((f"/blog/{post['date']}-{post['slug']}/",post['title'],author+'　'+post['date'],post['description']))
    rows=''.join(f'<a class="line" href="{escape(url)}"><small>{escape(label)}</small><b>{escape(name)}</b><p>{escape(desc)}</p><i>→</i></a>\n' for url,name,label,desc in results)
    page(root,'ask','サイト内検索 | 田中 志','アプリ、関連サイト、ブログ記事のタイトルや概要から探せます。',f'''
<section class="prose"><h1>サイト内検索</h1>
<p>「ももに聞く」は休止中です。こちらで作品やブログの記事を探せます。</p>
<label hidden class="lookup">作品名・記事タイトル・概要から検索
<input type="search" id="lookup" placeholder="短答、哲学、もも日記など" autocomplete="off"></label>
<noscript>この下の一覧からお選びください。</noscript>
<div id="count" role="status"></div><div id="results">{rows}</div></section>
<script defer src="/assets/search.js"></script>''')
