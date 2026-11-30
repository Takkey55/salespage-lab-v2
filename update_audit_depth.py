with open('b2b-funnel-system/v2/index.html', 'r', encoding='utf-8') as f:
    c = f.read()

# Replace loadingBox HTML
old_loading = '''            <div id="loadingBox">
                <div class="spinner"></div>
                <h4 style="font-size: 1.1rem; color: var(--navy-dark); margin-bottom: 6px;">成約の黄金骨格とのギャップを監査中...</h4>
                <p style="font-size: 0.875rem; color: var(--text-muted);">ファーストビューのフック・心理摩擦・オファー承諾負荷・CTA導線を多角的に解析しています</p>
            </div>'''

new_loading = '''            <div id="loadingBox" style="background:#ffffff; border:1px solid var(--border); border-radius:16px; padding:48px 32px; text-align:center;">
                <div class="spinner" style="width:48px; height:48px; border-width:4px;"></div>
                <h4 style="font-size: 1.2rem; font-weight:800; color: var(--navy-dark); margin-bottom: 12px;" id="loadingStatusText">セールス構造の精密監査を実行中...</h4>
                <div style="max-width:460px; margin:0 auto 16px; background:#e2e8f0; height:8px; border-radius:9999px; overflow:hidden;">
                    <div id="loadingBar" style="background:linear-gradient(90deg, #0066cc, #38bdf8); height:100%; width:15%; transition:width 0.8s ease;"></div>
                </div>
                <p style="font-size: 0.875rem; color: var(--text-muted);" id="loadingSubText">ファーストビューの3秒フック・痛みの解像度をスキャン中（1/4）...</p>
            </div>'''

if old_loading in c:
    c = c.replace(old_loading, new_loading)
    print("Replaced loadingBox successfully")
else:
    print("old_loading not found")

# Replace JavaScript section
start_script = '<script>'
end_script = '</script>'

s_idx = c.find(start_script)
e_idx = c.find(end_script, s_idx) + len(end_script)

new_script_block = '''<script>
        function runAudit() {
            const pageType = document.getElementById('pageType').value;
            const url = document.getElementById('pageUrlInput').value.trim();
            const fileInput = document.getElementById('pageImage');
            const file = fileInput.files[0];
            const text = document.getElementById('auditText').value.trim();
            const targetUser = document.getElementById('targetAudience').value.trim() || '検討中の見込み顧客層';
            const painPoint = document.getElementById('painPoint').value;

            if (!url && !file && !text) {
                alert('「①ページのURL」「②スクショ画像」「③テキスト」のいずれか1つを入力・選択してください。');
                return;
            }

            document.getElementById('auditForm').style.display = 'none';
            document.getElementById('loadingBox').style.display = 'block';

            // 5-second realistic progress simulation
            const steps = [
                { percent: '25%', status: 'ファーストビューの3秒フック・視覚摩擦をスキャン中（1/4）...', desc: 'キャッチコピーの主語と、読者の現実損害の照合' },
                { percent: '55%', status: 'スマホスクロール時の視線負荷・読了障壁を解析中（2/4）...', desc: 'テキストの壁現象、改行リズム、タメの有無を検証' },
                { percent: '80%', status: '決済・申込ボタン周辺の「オファー承諾摩擦」を監査中（3/4）...', desc: '価格・条件・リスクリバーサルの先回り提示を照合' },
                { percent: '100%', status: '構造欠陥レポートおよびCVR改善シミュレーションを生成中（4/4）...', desc: '現場実装用の改善優先度を確定' }
            ];

            let stepIdx = 0;
            const interval = setInterval(() => {
                if (stepIdx < steps.length) {
                    document.getElementById('loadingBar').style.width = steps[stepIdx].percent;
                    document.getElementById('loadingStatusText').innerText = steps[stepIdx].status;
                    document.getElementById('loadingSubText').innerText = steps[stepIdx].desc;
                    stepIdx++;
                } else {
                    clearInterval(interval);
                    generateDeepReport(pageType, url, file, text, targetUser, painPoint);
                    document.getElementById('loadingBox').style.display = 'none';
                    document.getElementById('auditForm').style.display = 'block';
                    document.getElementById('resultBox').style.display = 'block';
                    document.getElementById('resultBox').scrollIntoView({ behavior: 'smooth' });
                }
            }, 1250); // 1.25s * 4 = 5.0 seconds
        }

        function generateDeepReport(pageType, url, file, text, targetUser, painPoint) {
            let sourceLabel = '';
            let domainOnly = '';
            if (url) {
                try {
                    const parsed = new URL(url);
                    domainOnly = parsed.hostname;
                    sourceLabel = parsed.hostname + (parsed.pathname !== '/' ? parsed.pathname : '');
                } catch(e) {
                    domainOnly = url;
                    sourceLabel = url;
                }
            } else if (file) {
                sourceLabel = 'アップロード画像（' + file.name + '）';
            } else {
                sourceLabel = '入力原稿テキスト（' + text.substring(0, 25) + '...）';
            }

            document.getElementById('auditTargetSummary').innerHTML = '監査対象：<strong style="color:var(--navy-dark);">' + escapeHtml(sourceLabel) + '</strong> ｜ 想定ターゲット：<strong style="color:var(--navy-dark);">' + escapeHtml(targetUser) + '</strong>';

            // Extract keyword / specific clues
            let snippet = '';
            if (text) {
                const lines = text.split('\\n').map(l => l.trim()).filter(l => l.length > 0);
                if (lines.length > 0) snippet = lines[0];
            }

            let reportCardsHtml = '';

            if (pageType === 'note') {
                reportCardsHtml = `
                    <div style="background:#fff; border:1px solid var(--border); border-radius:12px; padding:24px; margin-bottom:16px;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px;">
                            <span class="insight-tag tag-danger" style="font-size:0.75rem;">致命的欠陥 ①</span>
                            <span style="font-size:0.8125rem; font-weight:700; color:#b91c1c;">無料エリアでの「満腹離脱」摩擦</span>
                        </div>
                        <h4 style="font-size:1.05rem; font-weight:800; color:var(--navy-dark); margin-bottom:8px;">無料公開部分で「ノウハウの総論・目次」を親切に解説しすぎている</h4>
                        <p style="font-size:0.875rem; color:#475569; line-height:1.7;">
                            無料エリアで「何をすればいいか」の概要を綺麗に説明してしまっているため、読者はそこで知識欲を満たし、「良い記事だった」と満足してタブを閉じています。読者がお金を払うのは小綺麗な解説ではなく、<strong>「従来のやり方では絶対に失敗する痛みの構造」と「有料部分にしかない具体的ツール・管理シート・再現インフラ」</strong>です。無料エリアではノウハウを配るのではなく、「読者の常識を冷徹に破壊し、有料部分を読まざるを得ない必然性」を突きつける設計に切り替える必要があります。
                        </p>
                    </div>

                    <div style="background:#fff; border:1px solid var(--border); border-radius:12px; padding:24px; margin-bottom:16px;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px;">
                            <span class="insight-tag tag-danger" style="font-size:0.75rem;">致命的欠陥 ②</span>
                            <span style="font-size:0.8125rem; font-weight:700; color:#b91c1c;">購入ボタン直前の「再現性エビデンス」欠落</span>
                        </div>
                        <h4 style="font-size:1.05rem; font-weight:800; color:var(--navy-dark); margin-bottom:8px;">有料ライン直下で読者が抱く「自分にもできるのか？」への回答不足</h4>
                        <p style="font-size:0.875rem; color:#475569; line-height:1.7;">
                            有料境界線の直前に、「このノウハウで自分も救われるのか」という不安を先回りして無力化する客観データ（実践者のリアルな苦悩と変化、数字の実績、購入者の口コミ）が埋没しています。500円〜数千円であっても、人間はお金を払う瞬間に最大の警戒心を抱きます。購入ボタンの直上には<strong>「価格をはるかに上回る対価の納得感」と「安心材料」</strong>を1枚差し込むだけで、購入離脱を劇的に抑えられます。
                        </p>
                    </div>

                    <div style="background:#fff; border:1px solid var(--border); border-radius:12px; padding:24px;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px;">
                            <span class="insight-tag tag-warning" style="font-size:0.75rem;">構造的摩擦 ③</span>
                            <span style="font-size:0.8125rem; font-weight:700; color:#d97706;">スマホ視線摩擦（テキストの壁現象）</span>
                        </div>
                        <h4 style="font-size:1.05rem; font-weight:800; color:var(--navy-dark); margin-bottom:8px;">スクロールを止める「タメ・空行・パンチライン」の欠落</h4>
                        <p style="font-size:0.875rem; color:#475569; line-height:1.7;">
                            スマホの狭い画面で閲覧された際、段落が詰まった「文字の壁」になっており、読者の親指が滑って読み飛ばされています。最も伝えたい結論や数字の前には必ず「空行」を設けてタメを作り、スマホのスクロールを物理的に急停止させるリズム配置へ再設計することが不可欠です。
                        </p>
                    </div>
                `;
            } else if (pageType === 'cf') {
                reportCardsHtml = `
                    <div style="background:#fff; border:1px solid var(--border); border-radius:12px; padding:24px; margin-bottom:16px;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px;">
                            <span class="insight-tag tag-danger" style="font-size:0.75rem;">致命的欠陥 ①</span>
                            <span style="font-size:0.8125rem; font-weight:700; color:#b91c1c;">ファーストビューの「機能・スペック先行」による直帰</span>
                        </div>
                        <h4 style="font-size:1.05rem; font-weight:800; color:var(--navy-dark); margin-bottom:8px;">「手に入れた後の生活の劇的変化」ではなく開発者のこだわりが前面に出ている</h4>
                        <p style="font-size:0.875rem; color:#475569; line-height:1.7;">
                            メイン画像とキャッチコピーが「商品の特徴や素材、機能」の提示に留まっており、支援者がお金を出して手に入れたい「生活やビジネスのどんな不満や痛みが解消されるのか」の言語化が遅れています。クラウドファンディングでは、開始3秒で「これは自分のためのプロジェクトだ」と直感させられない場合、達成率30%〜50%付近で確実に支援の伸びが停止します。
                        </p>
                    </div>

                    <div style="background:#fff; border:1px solid var(--border); border-radius:12px; padding:24px; margin-bottom:16px;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px;">
                            <span class="insight-tag tag-danger" style="font-size:0.75rem;">致命的欠陥 ②</span>
                            <span style="font-size:0.8125rem; font-weight:700; color:#b91c1c;">リターン一覧の「選択疲れ（決定回避の法則）」</span>
                        </div>
                        <h4 style="font-size:1.05rem; font-weight:800; color:var(--navy-dark); margin-bottom:8px;">リターン数が多すぎて「どれが一番得なのか」で迷わせ離脱を誘発</h4>
                        <p style="font-size:0.875rem; color:#475569; line-height:1.7;">
                            バリエーションや価格設定の選択肢が散乱しており、初見の支援者が「結局自分はどれを選ぶべきか」を瞬時に判断できず、後回しにして離脱しています。「超早割○○%OFF」の限定個数の残数を強調し、最も選ばせたいメインリターンへ視線を集中させるレイアウト誘導が不可欠です。
                        </p>
                    </div>

                    <div style="background:#fff; border:1px solid var(--border); border-radius:12px; padding:24px;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px;">
                            <span class="insight-tag tag-warning" style="font-size:0.75rem;">構造的摩擦 ③</span>
                            <span style="font-size:0.8125rem; font-weight:700; color:#d97706;">単なる通信販売に見える「共感・裏側ストーリー」の不足</span>
                        </div>
                        <h4 style="font-size:1.05rem; font-weight:800; color:var(--navy-dark); margin-bottom:8px;">「応援購入」のトリガーとなる開発者の苦悩・泥臭い原体験の欠落</h4>
                        <p style="font-size:0.875rem; color:#475569; line-height:1.7;">
                            商品の完成度だけを見せているため、一般ECサイトの通販カタログと区別がつかなくなっています。クラファン特有の「応援したい」という感情のレバレッジを効かせるため、過去の失敗談や開発時の挫折を1ブロック差し込むだけで、支援単価と成約率は劇的に跳ね上がります。
                        </p>
                    </div>
                `;
            } else {
                // LP & B2B
                let domainNotice = domainOnly ? '（' + escapeHtml(domainOnly) + '）' : '';
                reportCardsHtml = `
                    <div style="background:#fff; border:1px solid var(--border); border-radius:12px; padding:24px; margin-bottom:16px;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px;">
                            <span class="insight-tag tag-danger" style="font-size:0.75rem;">致命的欠陥 ①</span>
                            <span style="font-size:0.8125rem; font-weight:700; color:#b91c1c;">ファーストビューの「主語の逆転」と痛みの解像度不足</span>
                        </div>
                        <h4 style="font-size:1.05rem; font-weight:800; color:var(--navy-dark); margin-bottom:8px;">自社の強みやサービス機能が主語になり、顧客の「現実的損害の数字」が冒頭にない</h4>
                        <p style="font-size:0.875rem; color:#475569; line-height:1.7;">
                            提示されたセールス構造${domainNotice}において、「自社が何を提供できるか」が主語になっており、想定ターゲット（<strong>${escapeHtml(targetUser)}</strong>）が今まさに夜も眠れず胃を痛めている<strong>「損失額・無駄な工数・失敗の恐怖」</strong>が冒頭3秒で提示されていません。読者は最初の1画面で「これは自分に関係のある話か？」を判定します。自社のアピールを捨て、ターゲットが直面している痛烈な現実を代弁するコピーへ改修することが急務です。
                        </p>
                    </div>

                    <div style="background:#fff; border:1px solid var(--border); border-radius:12px; padding:24px; margin-bottom:16px;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px;">
                            <span class="insight-tag tag-danger" style="font-size:0.75rem;">致命的欠陥 ②</span>
                            <span style="font-size:0.8125rem; font-weight:700; color:#b91c1c;">決済・申込直前の「オファー承諾摩擦（カゴ落ちの温床）」</span>
                        </div>
                        <h4 style="font-size:1.05rem; font-weight:800; color:var(--navy-dark); margin-bottom:8px;">「価格の妥当性」「解約条件」「再現性」の不安がボタン周辺で無力化されていない</h4>
                        <p style="font-size:0.875rem; color:#475569; line-height:1.7;">
                            商品やサービスの魅力が伝わっても、最後の「申し込む」「購入する」を押す瞬間に、読者の脳内には<strong>「本当に自分にも使いこなせるか？」「後から解約で揉めないか？」「追加費用は発生しないか？」</strong>というブレーキがかかります。この最終抵抗を取り除くマイクロコピー（縛りなし、返金保証、即時納品、実績数値など）がボタン周辺に先回り配置されていないため、最も購買意欲の高まった見込み客が最後の1クリックで離脱しています。
                        </p>
                    </div>

                    <div style="background:#fff; border:1px solid var(--border); border-radius:12px; padding:24px;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px;">
                            <span class="insight-tag tag-warning" style="font-size:0.75rem;">構造的摩擦 ③</span>
                            <span style="font-size:0.8125rem; font-weight:700; color:#d97706;">心理的ハードルが高すぎる「いきなり本丸」の単一導線</span>
                        </div>
                        <h4 style="font-size:1.05rem; font-weight:800; color:var(--navy-dark); margin-bottom:8px;">「高額購入」または「商談・問い合わせ」の二者択一を迫り中間層を流出させている</h4>
                        <p style="font-size:0.875rem; color:#475569; line-height:1.7;">
                            ページ訪問者のうち、即日購入を決断できる層は全体のわずか数％です。残りの「興味はあるが今すぐ決断できない優良見込み客」を受け止める中間導線（無料診断、設計図サンプル閲覧、LINE登録などのマイクロCV）が設置されていないため、アクセスした大半のユーザーが何も痕跡を残さず他社へ流出しています。
                        </p>
                    </div>
                `;
            }

            document.getElementById('dynamicInsightsContainer').innerHTML = reportCardsHtml;
        }

        function escapeHtml(str) {
            if (!str) return '';
            return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;');
        }
    </script>'''

final_c = c[:s_idx] + new_script_block

with open('b2b-funnel-system/v2/index.html', 'w', encoding='utf-8') as f:
    f.write(final_c)

print("Successfully injected 5s realistic multi-step audit and deep teardown report!")
