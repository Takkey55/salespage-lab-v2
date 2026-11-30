import re

with open('b2b-funnel-system/v2/index.html', 'r', encoding='utf-8') as f:
    c = f.read()

# Locate from <div id="resultBox"> to the end of <script>
start_marker = '<div id="resultBox">'
end_marker = '</script>'

s_idx = c.find(start_marker)
e_idx = c.find(end_marker, s_idx) + len(end_marker)

if s_idx == -1 or e_idx == -1:
    print("Markers not found!")
    exit(1)

new_content = '''<div id="resultBox">
                <div style="text-align: center; margin-bottom: 28px;">
                    <span class="badge" style="background:#fee2e2; color:#991b1b; margin-bottom: 8px;">精密監査報告書</span>
                    <h2 style="font-size: 1.55rem; font-weight: 800; color: var(--navy-dark);" id="auditResultHeading">特定された構造摩擦と成約ボトルネック</h2>
                    <p style="font-size: 0.875rem; color: var(--text-muted); margin-top: 6px;" id="auditTargetSummary"></p>
                </div>

                <div class="score-cards">
                    <div class="score-card">
                        <div class="score-title">ファーストビュー訴求力</div>
                        <div class="score-value score-danger" id="scoreFv">38<span style="font-size: 1.1rem;"> / 100</span></div>
                        <div class="score-desc" id="scoreFvDesc">自社都合の言葉が先行し「読者の現実損害」が未提示</div>
                    </div>
                    <div class="score-card">
                        <div class="score-title">推定スクロール離脱リスク</div>
                        <div class="score-value score-warning" id="scoreBounce">78<span style="font-size: 1.1rem;">%</span></div>
                        <div class="score-desc" id="scoreBounceDesc">最初の画面で約4人中3人がスワイプ離脱する構造摩擦</div>
                    </div>
                    <div class="score-card">
                        <div class="score-title">成約率（CVR）改善伸びしろ</div>
                        <div class="score-value score-success" id="scoreUpside">+240<span style="font-size: 1.1rem;">%</span></div>
                        <div class="score-desc" id="scoreUpsideDesc">FVの再設計とボタン周辺の摩擦除去で狙えるレバレッジ</div>
                    </div>
                </div>

                <!-- Specific Teardown Insights -->
                <div class="insight-section">
                    <h3 style="border-bottom: 2px solid var(--border); padding-bottom: 12px; margin-bottom: 20px;">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="var(--danger)" stroke-width="2.5"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
                        外部参謀視点で特定した「3大流出ポイント」の具体的検証
                    </h3>

                    <div id="dynamicInsightsContainer">
                        <!-- Rendered by JS based on input -->
                    </div>
                </div>

                <!-- ROI Projection -->
                <div style="background: #f8fafc; border: 1px solid var(--border); border-radius: 12px; padding: 24px; margin-bottom: 32px;">
                    <h4 style="font-size: 0.95rem; font-weight: 800; color: var(--navy-dark); margin-bottom: 8px; display:flex; align-items:center; gap:8px;">
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--primary)" stroke-width="2.5"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
                        構造改修による「広告CPAおよび成約数」のシミュレーション
                    </h4>
                    <p style="font-size: 0.875rem; color: var(--text-muted); line-height: 1.6;" id="simulationText">
                        月間訪問数が1,000UUの場合、現行の推定CVR（約0.8%＝8件獲得）に対し、ファーストビューの3秒フックとオファー直前の不安解消マイクロコピーを実装することで、CVR 2.2%〜2.6%（22件〜26件獲得）への改善余地があります。広告費を1円も増やさずに獲得件数が約2.8倍に跳ね上がる構造的レバレッジが存在します。
                    </p>
                </div>

                <!-- CTA to Surgery / Package -->
                <div class="cta-box">
                    <span class="cta-badge">完全非同期 ｜ 72時間完了納品</span>
                    <h3 style="font-size: 1.4rem;">上記で特定されたボトルネックを、<br>Zoom面談一切なし・72時間以内に修正納品しませんか？</h3>
                    <p>数十万〜数百万円かけてデザイン全体を作り直す必要はありません。<br>読者が「自分に関係がある」と直感し、迷わず決済へ進む【完成コピー原稿 ＋ ワイヤーフレーム】を現場へ直接納品します。</p>
                    <a href="/surgery/" class="btn-cta">
                        72時間 集中改善パッケージの詳細・納品サンプルを見る
                        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="9 18 15 12 9 6"/></svg>
                    </a>
                    <div class="cta-sub">※多忙な経営者・事業主の時間を奪わないテキスト完結 ｜ 定価98,000円（税込・買い切り） ｜ 月間先着3枠限定</div>
                </div>
            </div>
        </div>
    </main>

    <footer>
        <div class="footer-brand">Funnel Architect Advisory</div>
        <p>代表・事業参謀：香月 隆之（Kazuki Takayuki）</p>
        <p style="margin-top: 6px;">&copy; 2026 Funnel Architect Advisory. All rights reserved.</p>
    </footer>

    <script>
        function runAudit() {
            const pageType = document.getElementById('pageType').value;
            const url = document.getElementById('pageUrlInput').value.trim();
            const fileInput = document.getElementById('pageImage');
            const file = fileInput.files[0];
            const text = document.getElementById('auditText').value.trim();
            const targetUser = document.getElementById('targetAudience').value.trim() || '検討中の見込み顧客';
            const painPoint = document.getElementById('painPoint').value;

            if (!url && !file && !text) {
                alert('「①ページのURL」「②スクショ画像」「③テキスト」のいずれか1つを入力・選択してください。');
                return;
            }

            document.getElementById('auditForm').style.display = 'none';
            document.getElementById('loadingBox').style.display = 'block';

            setTimeout(() => {
                generateDeepReport(pageType, url, file, text, targetUser, painPoint);
                document.getElementById('loadingBox').style.display = 'none';
                document.getElementById('auditForm').style.display = 'block';
                document.getElementById('resultBox').style.display = 'block';
                document.getElementById('resultBox').scrollIntoView({ behavior: 'smooth' });
            }, 1400);
        }

        function generateDeepReport(pageType, url, file, text, targetUser, painPoint) {
            let sourceLabel = '';
            if (url) {
                try {
                    const parsed = new URL(url);
                    sourceLabel = parsed.hostname + (parsed.pathname !== '/' ? parsed.pathname : '');
                } catch(e) {
                    sourceLabel = url;
                }
            } else if (file) {
                sourceLabel = 'アップロード画像（' + file.name + '）';
            } else {
                sourceLabel = '入力原稿テキスト（' + text.substring(0, 25) + '...）';
            }

            document.getElementById('auditTargetSummary').innerHTML = '対象：<span style="color:var(--navy-dark); font-weight:700;">' + escapeHtml(sourceLabel) + '</span> ｜ 想定ターゲット：<span style="color:var(--navy-dark); font-weight:700;">' + escapeHtml(targetUser) + '</span>';

            let snippet = '';
            if (text) {
                const lines = text.split('\\n').map(l => l.trim()).filter(l => l.length > 0);
                if (lines.length > 0) snippet = lines[0];
            }

            let point1_title = '';
            let point1_body = '';
            let point2_title = '';
            let point2_body = '';
            let point3_title = '';
            let point3_body = '';

            if (pageType === 'note') {
                point1_title = '1. 有料枠直前の「無料エリア設計」における痛みの深掘り不足と目次の先出し摩擦';
                point1_body = '無料エリアで「ノウハウの目次や総論」を親切に解説しすぎており、読者がそこで満腹になって離脱しています。読者が本当に金を出して買いたいのは小綺麗なノウハウではなく「日々のリアルな胃の痛みから解放される具体的道具・テンプレート」です。無料部分で「なぜ従来のやり方では絶対に資金や時間を溶かすのか」の構造的理由をえぐり、有料ライン直下でしか手に入らないインフラを提示する設計へ改修が必要です。';

                point2_title = '2. 「購入ボタン」直前の再現性エビデンス（社会的証明）の埋没';
                point2_body = 'noteの購入ボタン直前に、「自分にも同じように実践できるのか」という読者の不安を先回りして無力化する具体的実績データや受講者のリアルな声が不足しています。購入ボタンを押す最後の1クリックで読者が躊躇して画面を閉じる最大の原因です。';

                point3_title = '3. スマホ閲覧時の「視線摩擦（改行・タメ・空行の欠落）」による読み飛ばし';
                point3_body = 'スマホでスクロールした際、横に詰まった文字の壁になっており、読者の指が滑って本質的なパンチラインが読者の脳に刺さっていません。重要な結論の手前に必ず意図的な「空行」を入れ、スクロールの手を物理的に止めさせるリズムの再設計が急務です。';
            } else if (pageType === 'cf') {
                point1_title = '1. ファーストビュー（キービジュアル・見出し）の「プロダクト機能止まり」';
                point1_body = '支援者が手に入れた後の「生活や事業の劇的変化（ベネフィット）」ではなく、開発者のこだわりやスペック紹介が先行しています。Makuake等のクラウドファンディングでは、開始3秒で「これは自分のためのプロジェクトだ」と直感させられない場合、達成率30%〜50%付近で確実に支援が停滞します。';

                point2_title = '2. リターン一覧における「選択の迷い（パラドックス・オブ・チョイス）」と割引率の埋没';
                point2_body = 'リターンの選択肢が多すぎて、初見の支援者が「結局どれを支援するのが一番得なのか」で迷い、購入を後回しにして離脱しています。「超早割○○%OFF」の限定個数の残数を強調し、最も選ばせたいメインリターンへ視線を集中させるレイアウト誘導が不可欠です。';

                point3_title = '3. プロジェクト中盤における「開発の苦悩・裏側ストーリー」の欠落';
                point3_body = '単なる通信販売のカタログに見えてしまい、クラファン特有の「共感して応援したい」という感情のレバレッジが引けていません。過去の失敗談や開発時の挫折を1ブロック差し込むだけで、成約率は劇的に跳ね上がります。';
            } else {
                let quoteNotice = snippet ? '（入力抜粋：「' + escapeHtml(snippet.substring(0, 35)) + '...」）' : '';
                point1_title = '1. ファーストビューにおける「痛みの解像度」不足と主語のズレ';
                point1_body = '提示されたファーストビュー' + quoteNotice + 'において、「自社が提供できる特徴や機能」が主語になっており、想定読者（' + escapeHtml(targetUser) + '）が今まさに夜も眠れず胃を痛めている「具体的損失・失敗の数字」が冒頭で言語化されていません。読者は3秒以内に「自分とは無関係の売り込み」と判断して画面を閉じています。';

                point2_title = '2. スマホ閲覧時の「視線摩擦」と中間離脱を防ぐマイクロ導線の欠如';
                point2_body = 'いきなり「高額商品の購入」や「問い合わせ・商談」という心理的負担の重い決断を迫っています。スマホ画面で流し読みされる中、検討者が次のアクションを起こしやすい「ハードルの低い中間ステップ（診断、無料サンプル、LINE等）」が設置されておらず、検討意欲のあった読者が外部へ流出しています。';

                point3_title = '3. 決済・申込ボタン直前の「オファー承諾摩擦（リスクリバーサル不足）」';
                point3_body = '申込ボタン周辺に、読者が最後の瞬間に抱く「価格の妥当性」「解約・キャンセルの条件」「本当に自分にも効果があるのか」という不安を無力化するマイクロコピーが欠落しています。カゴ落ち・直前離脱を引き起こす最もクリティカルな要因です。';
            }

            const html = `
                <div class="insight-item">
                    <span class="insight-tag tag-danger">致命的</span>
                    <div class="insight-body">
                        <strong style="color:#b91c1c; font-size:1rem;">${point1_title}</strong>
                        <p style="margin-top:6px; line-height:1.65; color:#334155;">${point1_body}</p>
                    </div>
                </div>
                <div class="insight-item">
                    <span class="insight-tag tag-danger">致命的</span>
                    <div class="insight-body">
                        <strong style="color:#b91c1c; font-size:1rem;">${point2_title}</strong>
                        <p style="margin-top:6px; line-height:1.65; color:#334155;">${point2_body}</p>
                    </div>
                </div>
                <div class="insight-item">
                    <span class="insight-tag tag-warning">要注意</span>
                    <div class="insight-body">
                        <strong style="color:#d97706; font-size:1rem;">${point3_title}</strong>
                        <p style="margin-top:6px; line-height:1.65; color:#334155;">${point3_body}</p>
                    </div>
                </div>
            `;
            document.getElementById('dynamicInsightsContainer').innerHTML = html;
        }

        function escapeHtml(str) {
            if (!str) return '';
            return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;');
        }
    </script>'''

final_content = c[:s_idx] + new_content

with open('b2b-funnel-system/v2/index.html', 'w', encoding='utf-8') as f:
    f.write(final_content)

print("Successfully written dynamic audit engine to index.html!")
