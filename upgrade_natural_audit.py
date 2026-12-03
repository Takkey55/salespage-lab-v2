import json, re

with open("b2b-funnel-system/v2/benchmark_master.json", "r", encoding="utf-8") as f:
    bm_v101 = json.load(f)

with open("b2b-funnel-system/v2/index.html", "r", encoding="utf-8") as f:
    html = f.read()

# 1. Add responsive overflow-wrap CSS inside <style> if not present
wrap_css = """
        /* Responsive word wrap & readability fix */
        .card, .insight-section, #auditTargetSummary, #dynamicInsightsContainer, #simulationText {
            overflow-wrap: anywhere;
            word-break: break-word;
        }
"""
if "overflow-wrap: anywhere;" not in html:
    html = html.replace("</style>", wrap_css + "    </style>", 1)

# 2. Build clean, natural Japanese, real-URL-fetching JS engine
new_script = f"""    <script>
        const BENCHMARK_MASTER = {json.dumps(bm_v101, ensure_ascii=False, indent=2)};

        // Convert raw JSON field hints into natural Japanese
        function formatFormFieldsJa(raw) {{
            if (!raw) return '3〜5項目以内';
            const s = String(raw);
            if (s.includes('LINE')) return '1〜2項目（またはLINEのワンタップ登録）';
            if (s.includes('step-form')) return '3〜5項目（または選択式ステップフォーム）';
            if (s.includes('12-14')) return '12〜14要素以内（住所自動入力の活用）';
            return s.replace('-', '〜') + '項目以内';
        }}

        // Extract clean title & lead sentences from Jina Reader markdown or raw user text
        function extractReadableParts(rawText) {{
            if (!rawText) return {{ title: '', lead: '', fullClean: '' }};
            let title = '';
            const titleMatch = rawText.match(/^Title:\\s*(.+)$/m);
            if (titleMatch) {{
                title = titleMatch[1].trim();
            }}
            // Remove Jina metadata lines (Title:, URL Source:, Markdown Content:) and markdown image/link noise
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
            if (!title && lines.length > 0) {{
                title = lines[0];
            }}
            return {{
                title: title.substring(0, 90),
                lead: lead.substring(0, 110),
                fullClean: (title + '\\n' + lines.join('\\n')).trim()
            }};
        }}

        // Fetch real page content via CORS-enabled Jina Reader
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

        function detectIndustryV101(corpus, pageType) {{
            const lower = (corpus || '').toLowerCase();
            let bestInd = null;
            let maxHits = 0;

            for (const ind of BENCHMARK_MASTER.industries) {{
                let hits = 0;
                for (const sig of ind.classification_signals) {{
                    if (lower.includes(sig.toLowerCase())) hits++;
                }}
                if (hits > maxHits) {{
                    maxHits = hits;
                    bestInd = ind;
                }}
            }}

            if (!bestInd) {{
                if (pageType === 'note') {{
                    bestInd = BENCHMARK_MASTER.industries.find(i => i.industry_id === 'high_ticket_education_coaching');
                }} else if (pageType === 'cf' || pageType === 'lp') {{
                    bestInd = BENCHMARK_MASTER.industries.find(i => i.industry_id === 'd2c_repeat_ecommerce');
                }} else {{
                    bestInd = BENCHMARK_MASTER.industries.find(i => i.industry_id === 'b2b_consulting_agency');
                }}
            }}
            return bestInd;
        }}

        function evaluateFiveAxes(ind, cleanText) {{
            const w = ind.scoring_weights;
            const corpus = cleanText || '';

            const hasNumber = /[0-9０-９]+(%|％|円|万|時間|日|社|名|倍|件)/.test(corpus);
            const hasRiskReversal = /(無料|返金|縛りなし|解約|不要|営業.*なし|秘密厳守|キャンセル|お試し|0円)/.test(corpus);
            const hasSocialProof = /(実績|事例|口コミ|レビュー|満足度|累計|導入|受講生|評価|監修|資格|症例|年)/.test(corpus);
            const hasPain = /(悩み|課題|不安|離脱|失敗|高い|面倒|時間がない|売れない|伸びない|困って|消耗|溶け)/.test(corpus);
            const hasCta = /(申し込|登録|ダウンロード|診断|予約|購入|相談|問い合わせ|クリック|今すぐ|受け取る)/.test(corpus);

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
            const totalScore = scores.hook + scores.problem_and_empathy + scores.solution_and_usp + scores.offer_and_risk_reversal + scores.cta_and_flow;

            return {{
                scores,
                totalScore,
                flags: {{ hasNumber, hasRiskReversal, hasSocialProof, hasPain, hasCta }}
            }};
        }}

        function formatCvrBenchmarkJa(ind) {{
            const avg = ind.cvr_benchmarks.industry_average_or_median;
            const top = ind.cvr_benchmarks.top_tier_winning_reference;
            const avgVal = Object.values(avg)[0];
            const topVal = Object.entries(top).filter(([k]) => k !== 'diagnostic_target_note')[0][1];
            return {{
                shortLabel: `上位層目安 ${{topVal}}%`,
                summary: `同業界の中央値・平均は ${{avgVal}}% 前後、上位25%〜10%の勝ちページは ${{topVal}}% 水準です。`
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

            // 5.0-second 4-stage real-time progress bar (runs real URL fetch in parallel!)
            document.getElementById('auditForm').style.display = 'none';
            document.getElementById('resultBox').style.display = 'none';
            document.getElementById('loadingBox').style.display = 'block';
            document.getElementById('loadingBar').style.width = '15%';

            // Kick off real page fetch in parallel during the 5s scan
            let fetchedRawPromise = (!userText && url) ? fetchRealPageContent(url) : Promise.resolve(null);

            const steps = [
                {{ percent: '25%', status: '対象ページの本文・見出し構造を読み込み中（1/4）...', desc: 'ファーストビューの訴求と対象読者の一致度を確認しています' }},
                {{ percent: '55%', status: '業種別の成功パターンと5軸で定量採点中（2/4）...', desc: '課題への共感、独自性、信頼の裏付けを精査しています' }},
                {{ percent: '82%', status: '申込・購入ボタン周辺の心理摩擦を監査中（3/4）...', desc: '価格の分かりやすさや安心材料の抜け漏れを特定しています' }},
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
            const hasRealContent = extracted.fullClean.length >= 15;

            let displaySource = '';
            if (url) {{
                displaySource = url;
            }} else if (file) {{
                displaySource = 'アップロード画像（' + file.name + '）';
            }} else {{
                displaySource = '入力テキスト原稿';
            }}

            const corpus = extracted.fullClean + ' ' + (url || '') + ' ' + (targetUser || '');
            const ind = detectIndustryV101(corpus, pageType);
            const evalRes = evaluateFiveAxes(ind, extracted.fullClean);
            const cvrInfo = formatCvrBenchmarkJa(ind);
            const w = ind.scoring_weights;

            document.getElementById('auditTargetSummary').innerHTML =
                '監査対象：<strong style="color:var(--navy-dark);">' + escapeHtml(displaySource) + '</strong>' +
                ' ｜ 業種カテゴリ：<span class="badge" style="background:#e0f2fe; color:#0369a1; font-weight:700;">' + escapeHtml(ind.industry_name_ja) + '</span>';

            // Update top 3 metric cards
            const scoreNumEl = document.querySelector('.score-card:nth-child(1) .score-value');
            if (scoreNumEl) scoreNumEl.innerHTML = evalRes.totalScore + '<span style="font-size: 1rem; color: var(--text-muted); font-weight: 600;">/100</span>';

            const scrollRisk = Math.max(25, Math.min(82, 100 - evalRes.totalScore + 16));
            const riskNumEl = document.querySelector('.score-card:nth-child(2) .score-value');
            if (riskNumEl) riskNumEl.innerHTML = scrollRisk + '<span style="font-size: 1.1rem;">%</span>';

            const cvrNumEl = document.querySelector('.score-card:nth-child(3) .score-value');
            if (cvrNumEl) cvrNumEl.innerHTML = cvrInfo.shortLabel;

            const cvrSubEl = document.querySelector('.score-card:nth-child(3) .score-desc');
            if (cvrSubEl) cvrSubEl.innerText = cvrInfo.summary;

            // Notice if URL could not be auto-fetched (never put URL into Before!)
            let fetchNoticeHtml = '';
            if (!hasRealContent && url) {{
                fetchNoticeHtml = `
                    <div style="background:#fef2f2; border:1px solid #fecaca; border-radius:12px; padding:16px 20px; margin-bottom:20px; font-size:0.875rem; color:#991b1b; line-height:1.65;">
                        <strong>【本文の自動取得についてのご案内】</strong><br>
                        対象URL側のアクセス制限または動的描画により、ページ本文の自動読み込みが制限されました。より精密な個別診断と書き換え案をお出しするため、上の<strong>「③テキスト入力欄」へページの冒頭見出し〜申込ボタン付近の文章をコピペ</strong>して再度診断を実行してください。
                    </div>
                `;
            }}

            // 1. 5-Axis Quantitative Score Breakdown
            const axisRows = [
                {{ label: '冒頭3秒のつかみ（ファーストビュー）', score: evalRes.scores.hook, max: w.hook }},
                {{ label: '悩みへの共感・自分ごと化', score: evalRes.scores.problem_and_empathy, max: w.problem_and_empathy }},
                {{ label: '選ばれる理由・実績の裏付け', score: evalRes.scores.solution_and_usp, max: w.solution_and_usp }},
                {{ label: '申込時の安心感・ハードル除去', score: evalRes.scores.offer_and_risk_reversal, max: w.offer_and_risk_reversal }},
                {{ label: 'ボタン導線・入力のしやすさ', score: evalRes.scores.cta_and_flow, max: w.cta_and_flow }}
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

            // 2. Objective Strengths (citing real title/lead)
            const strengths = [];
            if (hasRealContent) {{
                strengths.push(`冒頭で『${{escapeHtml(extracted.title)}}』と明確なテーマを打ち出しており、読者が「何についてのページか」を瞬時に認識できる土台ができています。`);
            }}
            if (evalRes.flags.hasNumber) {{
                strengths.push('具体的な数字を交えて説明できているため、抽象的な言葉だけのページよりも信頼感が生まれやすい構成です。');
            }}
            if (evalRes.flags.hasRiskReversal) {{
                strengths.push('無料・返金・縛りなし等の安心材料に触れられており、申込直前の警戒心を和らげる意識が伝わります。');
            }}
            if (evalRes.flags.hasSocialProof) {{
                strengths.push('実績や事例、利用者の声に関する要素が含まれており、初見の読者が安心するための根拠が用意されています。');
            }}
            if (strengths.length === 0) {{
                strengths.push(`${{escapeHtml(targetUser)}}に向けて伝えたい軸が設定されています。ここに具体的な数字と安心材料を足すだけで、成約率は大きく伸びる余地があります。`);
            }}

            const strengthsHtml = `
                <div style="background:#f0fdf4; border:1px solid #bbf7d0; border-radius:12px; padding:20px; margin-bottom:20px;">
                    <h4 style="font-size:1.0rem; font-weight:800; color:#166534; margin-bottom:10px;">すでに優れている点（このまま活かすべき強み）</h4>
                    <ul style="margin-left:20px; font-size:0.875rem; color:#14532d; line-height:1.75;">
                        ${{strengths.map(s => '<li>' + s + '</li>').join('')}}
                    </ul>
                </div>
            `;

            // 3. Top 3 Bottlenecks in Natural Consultant Japanese
            let flawsHtml = '';
            const fvValues = Object.values(ind.first_view_requirements);
            const microExamples = ind.offer_and_risk_reversal.microcopy_examples || [];
            const formHintJa = formatFormFieldsJa(ind.offer_and_risk_reversal.optimal_form_fields || ind.offer_and_risk_reversal.optimal_checkout_elements);

            ind.top_3_drop_off_bottlenecks.forEach((bn, idx) => {{
                const tagColor = idx < 2 ? 'tag-danger' : 'tag-warning';
                const tagLabel = idx < 2 ? '優先改善ポイント 0' + bn.rank : '見直しポイント 0' + bn.rank;
                const fvReq = fvValues[idx] || fvValues[0];
                const microEx = microExamples[idx] || microExamples[0] || '';
                const quoteIntro = hasRealContent
                    ? `実際の表現（『${{escapeHtml(idx === 0 ? extracted.title : extracted.lead)}}』など）を踏まえて分析すると、`
                    : 'この業種の一般的な傾向と照らし合わせると、';

                flawsHtml += `
                    <div style="background:#fff; border:1px solid var(--border); border-radius:12px; padding:24px; margin-bottom:16px;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px; gap:8px; flex-wrap:wrap;">
                            <span class="insight-tag ${{tagColor}}" style="font-size:0.75rem;">${{tagLabel}}</span>
                            <span style="font-size:0.75rem; font-weight:700; color:var(--text-muted);">${{escapeHtml(ind.industry_name_ja)}}の成功パターンとの比較</span>
                        </div>
                        <h4 style="font-size:1.05rem; font-weight:800; color:var(--navy-dark); margin-bottom:10px;">${{escapeHtml(bn.pattern)}}</h4>
                        <p style="font-size:0.875rem; color:#475569; line-height:1.75; margin-bottom:12px;">
                            ${{quoteIntro}}${{escapeHtml(bn.psychological_mechanism)}}という心理的なブレーキが働き、せっかく興味を持った見込み客が途中で離脱しやすい状態です。
                        </p>
                        <div style="background:#eff6ff; border-left:3px solid var(--primary); padding:12px 16px; border-radius:0 8px 8px 0; font-size:0.84rem; color:#1e3a8a; line-height:1.7;">
                            <strong>【具体的な改善アクション】:</strong><br>
                            ${{escapeHtml(fvReq)}}を分かりやすく明示した上で、ボタンのすぐ近くに「${{escapeHtml(microEx)}}」といった安心の一言を添えてみてください。入力フォームは<strong>${{escapeHtml(formHintJa)}}</strong>に抑えると離脱を大幅に防げます。
                        </div>
                    </div>
                `;
            }});

            // 4. Clean Before -> After Rewrite Proposal (Never puts a URL in Before!)
            let rewriteHtml = '';
            if (hasRealContent) {{
                const beforeText = extracted.title;
                const topMicro = microExamples[0] || '登録不要・30秒で完了';
                const afterText = `${{targetUser}}へ｜「${{beforeText.substring(0, 26)}}」の悩みを解消し、迷わず次の一歩へ進む具体的な手順を公開（${{topMicro}}）`;

                rewriteHtml = `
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
            }}

            // Update Simulation & Benchmark Reference in natural Japanese
            const simEl = document.getElementById('simulationText');
            if (simEl) {{
                simEl.innerHTML =
                    '<strong>【同業界の成約率（CVR）目安と改善の伸びしろ】</strong><br>' +
                    escapeHtml(cvrInfo.summary) + '<br>' +
                    '<span style="font-size:0.82rem; color:#64748b; display:block; margin-top:6px;">全業種のLP中央値は ' + BENCHMARK_MASTER.cross_industry_rules.all_industry_lp_median_cvr_pct + '%、上位25%水準は ' + BENCHMARK_MASTER.cross_industry_rules.all_industry_lp_top_25_pct_unbounce + '% です（Unbounce 41,000ページ調査）。スマホ閲覧が約8割を占める現在、上記の離脱ポイントと入力の手間を整えるだけで、広告費を増やさずに成約数を大きく引き上げられます。</span>';
            }}

            document.getElementById('dynamicInsightsContainer').innerHTML = fetchNoticeHtml + breakdownHtml + strengthsHtml + flawsHtml + rewriteHtml;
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

print("Successfully refactored index.html with real URL fetch, natural Japanese, and responsive CSS!")
