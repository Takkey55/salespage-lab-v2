import json, re

with open("b2b-funnel-system/v2/benchmark_master.json", "r", encoding="utf-8") as f:
    bm_v101 = json.load(f)

with open("b2b-funnel-system/v2/index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Remove note / Brain from Hero copy, badges, and select dropdown
html = html.replace(
    "LP・クラウドファンディング・note等の販売ページテキストを入力するだけで、見込み客を取りこぼしている【致命的欠陥】と【成約率の伸びしろ】を即座に客観監査します。",
    "Web LP・EC単品通販・クラウドファンディング・BtoBサービスページのURLや本文を入力するだけで、見込み客を取りこぼしている【構造欠陥】と【成約率の伸びしろ】を即座に客観監査します。"
)
html = html.replace(
    "LP・クラファン・note等の販売ページテキストから致命的欠陥と成約率の伸びしろを即座に客観監査。",
    "Web LP・EC・クラウドファンディング・BtoBサービスページの離脱摩擦と成約率の伸びしろを客観監査。"
)
html = html.replace(
    "LP・EC・note・クラファンの成約率を落としている『構造摩擦』と改善処方箋を客観監査。",
    "Web LP・EC・クラウドファンディング・BtoBサービスページの成約率を落としている『構造摩擦』と改善案を客観監査。"
)

# Remove note badge from hero feature pills
html = re.sub(r'\s*<div class="hero-tag">✓\s*有料note\s*/\s*Brain[^<]*</div>', '', html)
html = re.sub(r'\s*<span[^>]*>✓\s*有料note\s*/\s*Brain[^<]*</span>', '', html)

# Clean select#pageType to strictly 3 targets (LP/EC, CF, B2B)
old_select_pattern = r'<select class="form-control" id="pageType">.*?</select>'
new_select = """<select class="form-control" id="pageType">
                            <option value="lp">一般Web LP / EC単品通販</option>
                            <option value="cf">クラウドファンディング（Makuake / CAMPFIRE等）</option>
                            <option value="b2b">BtoBサービス・問い合わせ・資料請求導線</option>
                        </select>"""
html = re.sub(old_select_pattern, new_select, html, flags=re.DOTALL)

# Clean footer text cleanly
html = html.replace("代表・事業参謀：香月 隆之（Kazuki Takayuki）", "代表：香月 隆之（Kazuki Takayuki）")

# 2. Inject strict CF/B2B/EC separation + empty-fetch guard (no dummy scores when content cannot be fetched)
new_script = f"""    <script>
        const BENCHMARK_MASTER = {json.dumps(bm_v101, ensure_ascii=False, indent=2)};

        // Dedicated Crowdfunding evaluation profile (zero EC subscription / Baymard contamination)
        const CROWDFUNDING_PROFILE = {{
            industry_id: 'crowdfunding',
            industry_name_ja: 'クラウドファンディング（Makuake / CAMPFIRE等）',
            primary_cv_actions: ['プロジェクトを応援購入する', '限定リターンを選択する'],
            cvr_summary: '一般的なクラファン達成ページの支援転換率は 2.0%〜4.5% 前後、上位のヒットプロジェクトは 6.0%〜10.0% 水準です。',
            cvr_short: '上位層目安 6〜10%',
            scoring_weights: {{
                hook: 25,
                problem_and_empathy: 20,
                solution_and_usp: 20,
                offer_and_risk_reversal: 15,
                cta_and_flow: 20
            }},
            first_view_requirements: [
                '商品の機能説明ではなく「支援者の生活・仕事がどう劇的に変わるか」のファーストビュー訴求',
                '超早割・早割の限定残数と、最もおすすめのメインリターン1点の視覚的強調',
                '「なぜこのプロジェクトを立ち上げたのか」という開発者の原体験・泥臭い開発ストーリー'
            ],
            top_3_drop_off_bottlenecks: [
                {{
                    rank: 1,
                    pattern: 'ファーストビューの「機能・スペック先行」による直帰',
                    psychological_mechanism: '支援者はスペック表ではなく「自分のどんな不満や課題が解消されるか」を冒頭3秒で判断するため、開発者のこだわりや仕様説明が先に来ると即離脱が起きます'
                }},
                {{
                    rank: 2,
                    pattern: 'リターン一覧の「選択疲れ（どれを選ぶべきか迷う摩擦）」',
                    psychological_mechanism: 'リターン種類やセット構成が多すぎて違いが一目で比較できないと、支援者は判断を後回しにしてそのままページを閉じてしまいます'
                }},
                {{
                    rank: 3,
                    pattern: '単なる通販カタログに見える「応援する理由（ストーリー）」の不足',
                    psychological_mechanism: 'クラファン特有の「この挑戦を応援したい」という感情トリガー（開発の苦労・原体験・実現したい未来）が弱いと、一般ECとの価格比較に巻き込まれて支援が伸び悩みます'
                }}
            ],
            microcopy_examples: [
                '【一番人気・超早割◯◯%OFF】先着◯名様限定リターンはこちら',
                '支援金額はプロジェクト実現のために大切に使用します（お届け予定：◯年◯月）',
                'まずは「お気に入り登録」で限定リターンの公開通知を受け取る'
            ]
        }};

        function formatFormFieldsJa(raw) {{
            if (!raw) return '3〜5項目以内';
            const s = String(raw);
            if (s.includes('step-form')) return '3〜5項目（または選択式ステップフォーム）';
            if (s.includes('12-14')) return '12〜14要素以内（住所自動入力の活用）';
            return s.replace('-', '〜') + '項目以内';
        }}

        function extractReadableParts(rawText) {{
            if (!rawText) return {{ title: '', lead: '', fullClean: '' }};
            let title = '';
            const titleMatch = rawText.match(/^Title:\\s*(.+)$/m);
            if (titleMatch) title = titleMatch[1].trim();

            let cleaned = rawText
                .replace(/^Title:.*$/gm, '')
                .replace(/^URL Source:.*$/gm, '')
                .replace(/^Published Time:.*$/gm, '')
                .replace(/^Markdown Content:.*$/gm, '')
                .replace(/!\\[[^\\]]*\\]\\([^)]*\\)/g, '')
                .replace(/\\[([^\\]]+)\\]\\([^)]*\\)/g, '$1')
                .replace(/^#+\\s*/gm, '')
                .replace(/\\*\\*/g, '');

            const lines = cleaned.split(/\\r?\\n+/)
                .map(l => l.trim())
                .filter(l => l.length >= 10 && !l.startsWith('http') && !l.startsWith('===') && !l.startsWith('---'));

            const lead = lines[0] || title || '';
            if (!title && lines.length > 0) title = lines[0];
            return {{
                title: title.substring(0, 90),
                lead: lead.substring(0, 110),
                fullClean: (title + '\\n' + lines.join('\\n')).trim()
            }};
        }}

        async function fetchRealPageContent(targetUrl) {{
            if (!targetUrl) return null;
            const controller = new AbortController();
            const timer = setTimeout(() => controller.abort(), 4500);
            try {{
                const resp = await fetch('https://r.jina.ai/' + targetUrl, {{
                    signal: controller.signal,
                    headers: {{ 'Accept': 'text/plain' }}
                }});
                clearTimeout(timer);
                if (!resp.ok) return null;
                const text = await resp.text();
                if (!text || text.length < 40) return null;
                return text;
            }} catch (e) {{
                clearTimeout(timer);
                return null;
            }}
        }}

        function selectProfileStrict(pageType, url, corpus) {{
            const lowerUrl = (url || '').toLowerCase();
            const lowerCorpus = (corpus || '').toLowerCase();

            // 1. Strict Crowdfunding separation
            if (pageType === 'cf' || lowerUrl.includes('camp-fire.jp') || lowerUrl.includes('makuake.com') || lowerUrl.includes('readyfor.jp')) {{
                return {{ isCf: true, profile: CROWDFUNDING_PROFILE }};
            }}

            // 2. Strict B2B separation (never mix EC subscription benchmarks)
            if (pageType === 'b2b') {{
                const b2bList = BENCHMARK_MASTER.industries.filter(i => i.industry_id === 'b2b_saas' || i.industry_id === 'b2b_consulting_agency' || i.industry_id === 'legal_professional_b2c');
                let best = b2bList[1]; // default consulting/agency
                let maxHits = 0;
                for (const ind of b2bList) {{
                    let hits = 0;
                    for (const sig of ind.classification_signals) {{
                        if (lowerCorpus.includes(sig.toLowerCase())) hits++;
                    }}
                    if (hits > maxHits) {{ maxHits = hits; best = ind; }}
                }}
                return {{ isCf: false, profile: best }};
            }}

            // 3. LP / EC / Local Clinic / Real Estate (excluding education/note)
            const lpList = BENCHMARK_MASTER.industries.filter(i => i.industry_id !== 'high_ticket_education_coaching');
            let best = BENCHMARK_MASTER.industries.find(i => i.industry_id === 'd2c_repeat_ecommerce');
            let maxHits = 0;
            for (const ind of lpList) {{
                let hits = 0;
                for (const sig of ind.classification_signals) {{
                    if (lowerCorpus.includes(sig.toLowerCase())) hits++;
                }}
                if (hits > maxHits) {{ maxHits = hits; best = ind; }}
            }}
            return {{ isCf: false, profile: best }};
        }}

        function evaluateFiveAxes(w, cleanText) {{
            const corpus = cleanText || '';
            const hasNumber = /[0-9０-９]+(%|％|円|万|時間|日|社|名|倍|件)/.test(corpus);
            const hasRiskReversal = /(無料|返金|縛りなし|解約|不要|営業.*なし|秘密厳守|キャンセル|お試し|0円|保証|限定)/.test(corpus);
            const hasSocialProof = /(実績|事例|口コミ|レビュー|満足度|累計|導入|評価|監修|資格|症例|支援|応援)/.test(corpus);
            const hasPain = /(悩み|課題|不安|離脱|失敗|高い|面倒|時間がない|売れない|伸びない|困って|消耗|負担)/.test(corpus);
            const hasCta = /(申し込|登録|ダウンロード|診断|予約|購入|相談|問い合わせ|支援|リターン|今すぐ)/.test(corpus);

            const ratioHook = (corpus.length > 30 ? 0.58 : 0.45) + (hasNumber ? 0.22 : 0);
            const ratioProb = 0.48 + (hasPain ? 0.32 : 0);
            const ratioUsp = 0.48 + (hasSocialProof ? 0.28 : 0) + (hasNumber ? 0.10 : 0);
            const ratioOffer = 0.42 + (hasRiskReversal ? 0.36 : 0);
            const ratioCta = 0.48 + (hasCta ? 0.28 : 0);

            const scores = {{
                hook: Math.min(w.hook, Math.max(Math.round(w.hook * 0.35), Math.round(w.hook * ratioHook))),
                problem_and_empathy: Math.min(w.problem_and_empathy, Math.max(Math.round(w.problem_and_empathy * 0.35), Math.round(w.problem_and_empathy * ratioProb))),
                solution_and_usp: Math.min(w.solution_and_usp, Math.max(Math.round(w.solution_and_usp * 0.35), Math.round(w.solution_and_usp * ratioUsp))),
                offer_and_risk_reversal: Math.min(w.offer_and_risk_reversal, Math.max(Math.round(w.offer_and_risk_reversal * 0.30), Math.round(w.offer_and_risk_reversal * ratioOffer))),
                cta_and_flow: Math.min(w.cta_and_flow, Math.max(Math.round(w.cta_and_flow * 0.35), Math.round(w.cta_and_flow * ratioCta)))
            }};
            return {{
                scores,
                totalScore: scores.hook + scores.problem_and_empathy + scores.solution_and_usp + scores.offer_and_risk_reversal + scores.cta_and_flow,
                flags: {{ hasNumber, hasRiskReversal, hasSocialProof, hasPain, hasCta }}
            }};
        }}

        async function runAudit() {{
            const pageType = document.getElementById('pageType').value;
            const url = document.getElementById('pageUrlInput').value.trim();
            const fileInput = document.getElementById('pageImage');
            const file = fileInput.files[0];
            const userText = document.getElementById('auditText').value.trim();
            const targetUser = document.getElementById('targetAudience').value.trim() || '検討中の見込み顧客';
            const painPoint = document.getElementById('painPoint').value;

            if (!url && !file && !userText) {{
                alert('「①ページのURL」「②スクショ画像」「③テキスト」のいずれか1つを入力・選択してください。');
                return;
            }}

            document.getElementById('auditForm').style.display = 'none';
            document.getElementById('resultBox').style.display = 'none';
            document.getElementById('loadingBox').style.display = 'block';
            document.getElementById('loadingBar').style.width = '15%';

            let fetchedRawPromise = (!userText && url) ? fetchRealPageContent(url) : Promise.resolve(null);

            const steps = [
                {{ percent: '25%', status: '対象ページの本文・見出し構造を読み込み中（1/4）...', desc: 'ファーストビューの訴求と対象読者の一致度を確認しています' }},
                {{ percent: '55%', status: '業種別の成功パターンと5軸で定量採点中（2/4）...', desc: '課題への共感、独自性、信頼の裏付けを精査しています' }},
                {{ percent: '82%', status: '申込・支援ボタン周辺の心理摩擦を監査中（3/4）...', desc: '条件の分かりやすさや安心材料の抜け漏れを特定しています' }},
                {{ percent: '100%', status: '診断レポートと改善コピー案を作成中（4/4）...', desc: '現場ですぐ直せる優先ポイントと書き換え案をまとめています' }}
            ];

            for (let i = 0; i < steps.length; i++) {{
                document.getElementById('loadingBar').style.width = steps[i].percent;
                document.getElementById('loadingStatusText').innerText = steps[i].status;
                document.getElementById('loadingSubText').innerText = steps[i].desc;
                await new Promise(r => setTimeout(r, 1250));
            }}

            const fetchedRaw = await fetchedRawPromise;
            generateNaturalReport(pageType, url, file, userText, fetchedRaw, targetUser, painPoint);

            document.getElementById('loadingBox').style.display = 'none';
            document.getElementById('auditForm').style.display = 'block';
            document.getElementById('resultBox').style.display = 'block';
            document.getElementById('resultBox').scrollIntoView({{ behavior: 'smooth' }});
        }}

        function generateNaturalReport(pageType, url, file, userText, fetchedRaw, targetUser, painPoint) {{
            const rawSource = userText || fetchedRaw || '';
            const extracted = extractReadableParts(rawSource);
            const hasRealContent = extracted.fullClean.length >= 20;

            const scoreCardsEl = document.querySelector('.score-cards');
            const simBoxEl = document.getElementById('simulationText') ? document.getElementById('simulationText').parentElement : null;

            const {{ isCf, profile }} = selectProfileStrict(pageType, url, extracted.fullClean + ' ' + targetUser);

            let displaySource = url || (file ? 'アップロード画像（' + file.name + '）' : '入力テキスト原稿');
            document.getElementById('auditTargetSummary').innerHTML =
                '監査対象：<strong style="color:var(--navy-dark);">' + escapeHtml(displaySource) + '</strong>' +
                ' ｜ 対象カテゴリ：<span class="badge" style="background:#e0f2fe; color:#0369a1; font-weight:700;">' + escapeHtml(profile.industry_name_ja) + '</span>';

            // STRICT GUARD: Never output fake/generic scores or bottlenecks if page body could not be fetched!
            if (!hasRealContent) {{
                if (scoreCardsEl) scoreCardsEl.style.display = 'none';
                if (simBoxEl) simBoxEl.style.display = 'none';
                document.getElementById('dynamicInsightsContainer').innerHTML = `
                    <div style="background:#fff7ed; border:1px solid #fed7aa; border-radius:12px; padding:28px 24px; margin-bottom:24px; line-height:1.8;">
                        <h4 style="font-size:1.1rem; font-weight:800; color:#9a3412; margin-bottom:12px;">対象ページの本文を自動取得できませんでした</h4>
                        <p style="font-size:0.9rem; color:#7c2d12; margin-bottom:16px;">
                            ご入力いただいたURL（<strong>${{escapeHtml(displaySource)}}</strong>）は、サイト側のアクセス制限または画像中心の構成のため、ページ本文の自動読み込みができませんでした。<br>
                            不正確な推測による誤診断を防ぐため、スコアおよび改善提案の出力を停止しています。
                        </p>
                        <div style="background:#ffffff; border:1px solid #ffedd5; border-radius:8px; padding:16px; font-size:0.875rem; color:#1e293b;">
                            <strong>【正確な診断を実行する手順（30秒）】</strong><br>
                            お手数ですが、診断したいページの<strong>「冒頭の見出し〜申し込み（支援・問い合わせ）ボタン付近の文章」</strong>をコピーし、上の<strong>「③ キャッチコピー等の文章を直接入力」欄</strong>に貼り付けて再度診断を実行してください。
                        </div>
                    </div>
                `;
                return;
            }}

            // Restore cards when real content IS present
            if (scoreCardsEl) scoreCardsEl.style.display = 'grid';
            if (simBoxEl) simBoxEl.style.display = 'block';

            const w = profile.scoring_weights;
            const evalRes = evaluateFiveAxes(w, extracted.fullClean);

            let cvrShort = '';
            let cvrSummary = '';
            if (isCf) {{
                cvrShort = profile.cvr_short;
                cvrSummary = profile.cvr_summary;
            }} else {{
                const avgVal = Object.values(profile.cvr_benchmarks.industry_average_or_median)[0];
                const topVal = Object.entries(profile.cvr_benchmarks.top_tier_winning_reference).filter(([k]) => k !== 'diagnostic_target_note')[0][1];
                cvrShort = `上位層目安 ${{topVal}}%`;
                cvrSummary = `同業界の中央値・平均は ${{avgVal}}% 前後、上位25%〜10%の勝ちページは ${{topVal}}% 水準です。`;
            }}

            const scoreNumEl = document.querySelector('.score-card:nth-child(1) .score-value');
            if (scoreNumEl) scoreNumEl.innerHTML = evalRes.totalScore + '<span style="font-size: 1rem; color: var(--text-muted); font-weight: 600;">/100</span>';

            const scrollRisk = Math.max(25, Math.min(82, 100 - evalRes.totalScore + 16));
            const riskNumEl = document.querySelector('.score-card:nth-child(2) .score-value');
            if (riskNumEl) riskNumEl.innerHTML = scrollRisk + '<span style="font-size: 1.1rem;">%</span>';

            const cvrNumEl = document.querySelector('.score-card:nth-child(3) .score-value');
            if (cvrNumEl) cvrNumEl.innerHTML = cvrShort;

            const cvrSubEl = document.querySelector('.score-card:nth-child(3) .score-desc');
            if (cvrSubEl) cvrSubEl.innerText = cvrSummary;

            // 1. 5-Axis Quantitative Score Breakdown
            const axisRows = [
                {{ label: '冒頭3秒のつかみ（ファーストビュー）', score: evalRes.scores.hook, max: w.hook }},
                {{ label: '悩みへの共感・自分ごと化', score: evalRes.scores.problem_and_empathy, max: w.problem_and_empathy }},
                {{ label: '選ばれる理由・実績の裏付け', score: evalRes.scores.solution_and_usp, max: w.solution_and_usp }},
                {{ label: isCf ? 'リターン設計・応援する納得感' : '申込時の安心感・ハードル除去', score: evalRes.scores.offer_and_risk_reversal, max: w.offer_and_risk_reversal }},
                {{ label: isCf ? '支援ボタン導線・選びやすさ' : 'ボタン導線・入力のしやすさ', score: evalRes.scores.cta_and_flow, max: w.cta_and_flow }}
            ];

            const breakdownHtml = `
                <div style="background:#ffffff; border:1px solid var(--border); border-radius:12px; padding:22px; margin-bottom:20px;">
                    <h4 style="font-size:1.0rem; font-weight:800; color:var(--navy-dark); margin-bottom:14px;">5つの評価軸ごとの採点結果（計100点満点）</h4>
                    ${{axisRows.map(r => {{
                        const pct = Math.round((r.score / r.max) * 100);
                        const barColor = pct >= 75 ? '#10b981' : (pct >= 55 ? '#0066cc' : '#ef4444');
                        return `
                            <div style="margin-bottom:10px;">
                                <div style="display:flex; justify-content:space-between; font-size:0.8125rem; font-weight:600; color:var(--navy-dark); margin-bottom:4px;">
                                    <span>${{r.label}}</span>
                                    <span>${{r.score}} / ${{r.max}}点</span>
                                </div>
                                <div style="background:#e2e8f0; height:7px; border-radius:9999px; overflow:hidden;">
                                    <div style="background:${{barColor}}; height:100%; width:${{pct}}%;"></div>
                                </div>
                            </div>
                        `;
                    }}).join('')}}
                </div>
            `;

            // 2. Objective Strengths citing real text
            const strengths = [
                `冒頭で『${{escapeHtml(extracted.title)}}』と明確なテーマを打ち出しており、訪問者が「何のページか」を瞬時に認識できる土台ができています。`
            ];
            if (evalRes.flags.hasNumber) strengths.push('具体的な数字を交えて説明できているため、抽象的な言葉だけのページよりも信頼感が生まれやすい構成です。');
            if (evalRes.flags.hasRiskReversal) strengths.push(isCf ? '限定特典や保証・安心材料に触れられており、支援の背中を押す要素が入っています。' : '無料・返金・縛りなし等の安心材料に触れられており、申込直前の警戒心を和らげる意識が伝わります。');
            if (evalRes.flags.hasSocialProof) strengths.push('実績や事例、利用者の声に関する要素が含まれており、初見の読者が安心するための根拠が用意されています。');

            const strengthsHtml = `
                <div style="background:#f0fdf4; border:1px solid #bbf7d0; border-radius:12px; padding:20px; margin-bottom:20px;">
                    <h4 style="font-size:1.0rem; font-weight:800; color:#166534; margin-bottom:10px;">すでに優れている点（このまま活かすべき強み）</h4>
                    <ul style="margin-left:20px; font-size:0.875rem; color:#14532d; line-height:1.75;">
                        ${{strengths.map(s => '<li>' + s + '</li>').join('')}}
                    </ul>
                </div>
            `;

            // 3. Top 3 Bottlenecks strictly matched to context
            let flawsHtml = '';
            const fvValues = isCf ? profile.first_view_requirements : Object.values(profile.first_view_requirements);
            const microExamples = isCf ? profile.microcopy_examples : (profile.offer_and_risk_reversal.microcopy_examples || []);
            const formHintJa = isCf ? '' : formatFormFieldsJa(profile.offer_and_risk_reversal.optimal_form_fields || profile.offer_and_risk_reversal.optimal_checkout_elements);

            profile.top_3_drop_off_bottlenecks.forEach((bn, idx) => {{
                const tagColor = idx < 2 ? 'tag-danger' : 'tag-warning';
                const tagLabel = idx < 2 ? '優先改善ポイント 0' + bn.rank : '見直しポイント 0' + bn.rank;
                const fvReq = fvValues[idx] || fvValues[0];
                const microEx = microExamples[idx] || microExamples[0] || '';
                const formLine = isCf ? '' : `入力フォームは<strong>${{escapeHtml(formHintJa)}}</strong>に抑えると離脱を大幅に防げます。`;

                flawsHtml += `
                    <div style="background:#fff; border:1px solid var(--border); border-radius:12px; padding:24px; margin-bottom:16px;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px; gap:8px; flex-wrap:wrap;">
                            <span class="insight-tag ${{tagColor}}" style="font-size:0.75rem;">${{tagLabel}}</span>
                            <span style="font-size:0.75rem; font-weight:700; color:var(--text-muted);">${{escapeHtml(profile.industry_name_ja)}}の成功パターンとの比較</span>
                        </div>
                        <h4 style="font-size:1.05rem; font-weight:800; color:var(--navy-dark); margin-bottom:10px;">${{escapeHtml(bn.pattern)}}</h4>
                        <p style="font-size:0.875rem; color:#475569; line-height:1.75; margin-bottom:12px;">
                            実際の表現（『${{escapeHtml(idx === 0 ? extracted.title : extracted.lead)}}』など）を踏まえて分析すると、${{escapeHtml(bn.psychological_mechanism)}}。
                        </p>
                        <div style="background:#eff6ff; border-left:3px solid var(--primary); padding:12px 16px; border-radius:0 8px 8px 0; font-size:0.84rem; color:#1e3a8a; line-height:1.7;">
                            <strong>【具体的な改善アクション】:</strong><br>
                            ${{escapeHtml(fvReq)}}を分かりやすく明示した上で、ボタンのすぐ近くに「${{escapeHtml(microEx)}}」といった安心の一言を添えてみてください。${{formLine}}
                        </div>
                    </div>
                `;
            }});

            // 4. Concrete Before -> After Rewrite Proposal
            const beforeText = extracted.title;
            const topMicro = microExamples[0] || '登録不要・30秒で完了';
            const afterText = `${{targetUser}}へ｜「${{beforeText.substring(0, 28)}}」の課題を解消し、迷わず次の一歩へ進む具体的な解決策（${{topMicro}}）`;

            const rewriteHtml = `
                <div style="background:#fffbeb; border:1px solid #fde68a; border-radius:12px; padding:22px; margin-bottom:20px;">
                    <h4 style="font-size:1.0rem; font-weight:800; color:#92400e; margin-bottom:12px;">今すぐ効果が出る「冒頭コピー」の書き換え提案（Before → After）</h4>
                    <div style="font-size:0.86rem; color:#78350f; margin-bottom:12px; background:#ffffff; padding:14px; border-radius:8px; border:1px solid #fef3c7; line-height:1.65;">
                        <strong>【現在の表現（Before）】:</strong><br>
                        『${{escapeHtml(beforeText)}}』
                    </div>
                    <div style="font-size:0.86rem; color:#065f46; background:#ecfdf5; padding:14px; border-radius:8px; border:1px solid #a7f3d0; line-height:1.75;">
                        <strong>【改善案（After）】:</strong><br>
                        『${{escapeHtml(afterText)}}』<br>
                        <span style="font-size:0.78rem; color:#047857; display:block; margin-top:6px;">※「誰に向けた話か」を先頭に置き、読者が得られる具体的な変化と安心の一言をセットにすることで、冒頭3秒での離脱を防ぎます。</span>
                    </div>
                </div>
            `;

            const simEl = document.getElementById('simulationText');
            if (simEl) {{
                simEl.innerHTML =
                    '<strong>【同カテゴリの成約率（CVR）目安と改善の伸びしろ】</strong><br>' +
                    escapeHtml(cvrSummary) + '<br>' +
                    '<span style="font-size:0.82rem; color:#64748b; display:block; margin-top:6px;">スマホ閲覧が約8割を占める現在、上記の離脱ポイントと行動のハードルを整えるだけで、広告費や集客の手間を増やさずに成約数を大きく引き上げられます。</span>';
            }}

            document.getElementById('dynamicInsightsContainer').innerHTML = breakdownHtml + strengthsHtml + flawsHtml + rewriteHtml;
        }}

        function escapeHtml(str) {{
            if (!str) return '';
            return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;');
        }}
    </script>"""

start_idx = html.find("<script>")
end_idx = html.rfind("</script>") + len("</script>")
new_html = html[:start_idx] + new_script.lstrip() + html[end_idx:]

with open("b2b-funnel-system/v2/index.html", "w", encoding="utf-8") as f:
    f.write(new_html)

print("Successfully removed note/Brain, added strict CF/B2B/EC separation, and added empty-fetch guard!")
