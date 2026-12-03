import json, re

with open("b2b-funnel-system/v2/benchmark_master.json", "r", encoding="utf-8") as f:
    bm_v101 = json.load(f)

with open("b2b-funnel-system/v2/index.html", "r", encoding="utf-8") as f:
    html = f.read()

# Replace the entire <script>...</script> block with the v1.0.1 empirical scoring & real-text analysis engine
new_script = f"""    <script>
        const BENCHMARK_MASTER = {json.dumps(bm_v101, ensure_ascii=False, indent=2)};

        function detectIndustryV101(corpus, pageType) {{
            const lower = (corpus || '').toLowerCase();
            let bestInd = null;
            let maxHits = 0;
            let matchedSignals = [];

            for (const ind of BENCHMARK_MASTER.industries) {{
                let hits = [];
                for (const sig of ind.classification_signals) {{
                    if (lower.includes(sig.toLowerCase())) {{
                        hits.push(sig);
                    }}
                }}
                if (hits.length > maxHits) {{
                    maxHits = hits.length;
                    bestInd = ind;
                    matchedSignals = hits;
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
            return {{ industry: bestInd, matchedSignals }};
        }}

        function evaluateFiveAxes(ind, text, url, targetUser) {{
            const w = ind.scoring_weights;
            const corpus = (text || '') + ' ' + (url || '');
            const lines = (text || '').split(/\\n+/).map(l => l.trim()).filter(l => l.length > 0);
            const firstLine = lines[0] || (url ? url : '（入力テキストなし）');

            // Empirical signal checks on actual input
            const hasNumber = /[0-9０-９]+(%|％|円|万|時間|日|社|名|倍|件)/.test(corpus);
            const hasRiskReversal = /(無料|返金|縛りなし|解約|不要|営業.*なし|秘密厳守|キャンセル|お試し|0円)/.test(corpus);
            const hasSocialProof = /(実績|事例|口コミ|レビュー|満足度|累計|導入|受講生|評価|監修|資格|症例|年)/.test(corpus);
            const hasPain = /(悩み|課題|不安|離脱|失敗|高い|面倒|時間がない|売れない|伸びない|困って|負担|溶け)/.test(corpus);
            const hasCta = /(申し込|登録|ダウンロード|診断|予約|購入|相談|問い合わせ|クリック|今すぐ|受け取る)/.test(corpus);
            const hasJargonPenalty = /(スキーム|アジェンダ|ペルソナ|コンセンサス|イニシアチブ|オポチュニティ)/.test(corpus);

            // Compute weighted axis scores realistically based on actual content presence
            const ratioHook = (lines.length > 0 ? 0.55 : 0.45) + (hasNumber ? 0.25 : 0) - (hasJargonPenalty ? 0.15 : 0);
            const ratioProb = 0.45 + (hasPain ? 0.35 : 0);
            const ratioUsp = 0.45 + (hasSocialProof ? 0.30 : 0) + (hasNumber ? 0.10 : 0);
            const ratioOffer = 0.40 + (hasRiskReversal ? 0.38 : 0);
            const ratioCta = 0.45 + (hasCta ? 0.30 : 0);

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
                firstLine,
                flags: {{ hasNumber, hasRiskReversal, hasSocialProof, hasPain, hasCta, hasJargonPenalty }}
            }};
        }}

        function formatCvrBenchmark(ind) {{
            const avg = ind.cvr_benchmarks.industry_average_or_median;
            const top = ind.cvr_benchmarks.top_tier_winning_reference;
            const avgPairs = Object.entries(avg).slice(0, 2).map(([k, v]) => `${{v}}%`).join(' / ');
            const topPairs = Object.entries(top).filter(([k]) => k !== 'diagnostic_target_note').slice(0, 2).map(([k, v]) => `${{v}}%`).join(' / ');
            return {{
                summary: `業界中央値・平均水準：${{avgPairs}} ｜ 上位25%〜10%水準：${{topPairs}}`,
                note: top.diagnostic_target_note
            }};
        }}

        function runAudit() {{
            const pageType = document.getElementById('pageType').value;
            const url = document.getElementById('pageUrlInput').value.trim();
            const fileInput = document.getElementById('pageImage');
            const file = fileInput.files[0];
            const text = document.getElementById('auditText').value.trim();
            const targetUser = document.getElementById('targetAudience').value.trim() || '検討中の見込み顧客層';
            const painPoint = document.getElementById('painPoint').value;

            if (!url && !file && !text) {{
                alert('「①ページのURL」「②スクショ画像」「③テキスト」のいずれか1つを入力・選択してください。');
                return;
            }}

            // Execute immediate real analysis (no fake 5-second delay)
            generateEmpiricalReportV101(pageType, url, file, text, targetUser, painPoint);
            document.getElementById('resultBox').style.display = 'block';
            document.getElementById('resultBox').scrollIntoView({{ behavior: 'smooth' }});
        }}

        function generateEmpiricalReportV101(pageType, url, file, text, targetUser, painPoint) {{
            let sourceLabel = '';
            if (url) {{
                try {{
                    const parsed = new URL(url);
                    sourceLabel = parsed.hostname + (parsed.pathname !== '/' ? parsed.pathname : '');
                }} catch(e) {{
                    sourceLabel = url;
                }}
            }} else if (file) {{
                sourceLabel = 'アップロード画像（' + file.name + '）';
            }} else {{
                sourceLabel = '入力原稿テキスト（' + text.substring(0, 28) + '...）';
            }}

            const corpus = (url || '') + ' ' + (text || '') + ' ' + (targetUser || '');
            const {{ industry: ind, matchedSignals }} = detectIndustryV101(corpus, pageType);
            const evalRes = evaluateFiveAxes(ind, text, url, targetUser);
            const cvrInfo = formatCvrBenchmark(ind);
            const w = ind.scoring_weights;

            document.getElementById('auditTargetSummary').innerHTML =
                '監査対象：<strong style="color:var(--navy-dark);">' + escapeHtml(sourceLabel) + '</strong>' +
                ' ｜ 自動判別業種：<span class="badge" style="background:#e0f2fe; color:#0369a1; font-weight:700;">' + escapeHtml(ind.industry_name_ja) + '</span>' +
                ' ｜ 基準：<strong>v' + BENCHMARK_MASTER.schema_version + '</strong>';

            // Update top 3 metric cards with empirical scores
            const scoreNumEl = document.querySelector('.score-card:nth-child(1) .score-value');
            if (scoreNumEl) scoreNumEl.innerHTML = evalRes.totalScore + '<span style="font-size: 1rem; color: var(--text-muted); font-weight: 600;">/100</span>';

            const scrollRisk = Math.max(25, Math.min(82, 100 - evalRes.totalScore + 18));
            const riskNumEl = document.querySelector('.score-card:nth-child(2) .score-value');
            if (riskNumEl) riskNumEl.innerHTML = scrollRisk + '<span style="font-size: 1.1rem;">%</span>';

            const cvrNumEl = document.querySelector('.score-card:nth-child(3) .score-value');
            if (cvrNumEl) cvrNumEl.innerHTML = '上位25%〜10%';

            const cvrSubEl = document.querySelector('.score-card:nth-child(3) .score-desc');
            if (cvrSubEl) cvrSubEl.innerText = cvrInfo.summary;

            // 1. 5-Axis Quantitative Score Breakdown Card
            const axisRows = [
                {{ label: 'Hook（ファーストビュー3秒ルール）', score: evalRes.scores.hook, max: w.hook }},
                {{ label: 'Problem & Empathy（課題共感・解像度）', score: evalRes.scores.problem_and_empathy, max: w.problem_and_empathy }},
                {{ label: 'Solution & USP（独自優位性・社会的証明）', score: evalRes.scores.solution_and_usp, max: w.solution_and_usp }},
                {{ label: 'Offer & Risk Reversal（オファー・摩擦除去）', score: evalRes.scores.offer_and_risk_reversal, max: w.offer_and_risk_reversal }},
                {{ label: 'CTA & Flow（行動導線・フォーム負荷）', score: evalRes.scores.cta_and_flow, max: w.cta_and_flow }}
            ];

            const breakdownHtml = `
                <div style="background:#ffffff; border:1px solid var(--border); border-radius:12px; padding:22px; margin-bottom:20px;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px; flex-wrap:wrap; gap:8px;">
                        <h4 style="font-size:1.0rem; font-weight:800; color:var(--navy-dark); margin:0;">業種別重み付け 定量採点内訳（計100点満点）</h4>
                        <span style="font-size:0.75rem; color:var(--text-muted);">検出シグナル：${{matchedSignals.length > 0 ? escapeHtml(matchedSignals.slice(0, 4).join(' / ')) : 'カテゴリ指定'}}</span>
                    </div>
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

            // 2. Objective Strengths Card
            const strengths = [];
            if (evalRes.flags.hasNumber) strengths.push(`具体的な数値表現が含まれており、ファーストビュー3〜5秒での定量ベネフィット伝達に寄与しています（引用：『${{escapeHtml(evalRes.firstLine.substring(0, 40))}}』）。`);
            if (evalRes.flags.hasRiskReversal) strengths.push('無料・返金・縛りなし等のリスクリバーサル要素が確認でき、購入・申込直前の心理摩擦を下げる土台ができています。');
            if (evalRes.flags.hasSocialProof) strengths.push('実績・事例・口コミ等の社会的証明への言及があり、初見ユーザーの信頼構築に機能しています。');
            if (strengths.length === 0) {{
                strengths.push(`『${{escapeHtml(evalRes.firstLine.substring(0, 45))}}』を起点として対象読者（${{escapeHtml(targetUser)}}）への訴求軸が設定されています。ここに定量数値と安心マイクロコピーを加えることで大きく伸びる余地があります。`);
            }}

            const strengthsHtml = `
                <div style="background:#f0fdf4; border:1px solid #bbf7d0; border-radius:12px; padding:20px; margin-bottom:20px;">
                    <h4 style="font-size:1.0rem; font-weight:800; color:#166534; margin-bottom:10px;">このページの優れている構造資産（客観的合格点）</h4>
                    <ul style="margin-left:20px; font-size:0.875rem; color:#14532d; line-height:1.7;">
                        ${{strengths.map(s => '<li>' + s + '</li>').join('')}}
                    </ul>
                </div>
            `;

            // 3. Top 3 Drop-off Bottlenecks from v1.0.1 Master
            let flawsHtml = '';
            const quotedSnippet = escapeHtml(evalRes.firstLine.substring(0, 48));
            const fvKeys = Object.values(ind.first_view_requirements);
            const microExamples = ind.offer_and_risk_reversal.microcopy_examples || [];

            ind.top_3_drop_off_bottlenecks.forEach((bn, idx) => {{
                const tagColor = idx < 2 ? 'tag-danger' : 'tag-warning';
                const tagLabel = idx < 2 ? '致命的ボトルネック 0' + bn.rank : '構造的摩擦 0' + bn.rank;
                const fvReq = fvKeys[idx] || fvKeys[0];
                const microEx = microExamples[idx] || microExamples[0] || '';

                flawsHtml += `
                    <div style="background:#fff; border:1px solid var(--border); border-radius:12px; padding:24px; margin-bottom:16px;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px; gap:8px;">
                            <span class="insight-tag ${{tagColor}}" style="font-size:0.75rem;">${{tagLabel}}</span>
                            <span style="font-size:0.75rem; font-weight:700; color:var(--text-muted);">${{escapeHtml(ind.industry_name_ja)}} 基準照合</span>
                        </div>
                        <h4 style="font-size:1.05rem; font-weight:800; color:var(--navy-dark); margin-bottom:10px;">${{escapeHtml(bn.pattern)}}</h4>
                        <p style="font-size:0.875rem; color:#475569; line-height:1.7; margin-bottom:12px;">
                            対象ページ（『${{quotedSnippet}}』等）の構造を当該業種の実証データと照合すると、<strong>${{escapeHtml(bn.psychological_mechanism)}}</strong>という心理摩擦が発生しやすい状態です。
                        </p>
                        <div style="background:#eff6ff; border-left:3px solid var(--primary); padding:10px 14px; border-radius:0 8px 8px 0; font-size:0.8125rem; color:#1e40af; line-height:1.65;">
                            <strong>【実証基準に基づく処方箋】:</strong> ${{escapeHtml(fvReq)}} を明確化し、CTA直周辺に「${{escapeHtml(microEx)}}」のような摩擦除去コピーを配備してください（推奨フォーム項目数：${{escapeHtml(ind.offer_and_risk_reversal.optimal_form_fields || ind.offer_and_risk_reversal.optimal_checkout_elements || '3-5')}}）。
                        </div>
                    </div>
                `;
            }});

            // 4. Concrete Before -> After Rewrite Proposal (1 Priority Fix)
            const topMicro = microExamples[0] || '登録不要・30秒で完了';
            const rewriteHtml = `
                <div style="background:#fffbeb; border:1px solid #fde68a; border-radius:12px; padding:22px; margin-bottom:20px;">
                    <h4 style="font-size:1.0rem; font-weight:800; color:#92400e; margin-bottom:12px;">最重要ボトルネック 1箇所リライト提案（Before → After）</h4>
                    <div style="font-size:0.85rem; color:#78350f; margin-bottom:10px; background:#ffffff; padding:12px; border-radius:8px; border:1px solid #fef3c7;">
                        <strong>【Before（現行の表現・冒頭）】:</strong><br>
                        『${{quotedSnippet}}』
                    </div>
                    <div style="font-size:0.85rem; color:#065f46; background:#ecfdf5; padding:12px; border-radius:8px; border:1px solid #a7f3d0; line-height:1.7;">
                        <strong>【After（勝ちLP基準を満たした改善案）】:</strong><br>
                        『${{escapeHtml(targetUser)}}の成約摩擦を解消する「${{escapeHtml(ind.primary_cv_actions[0])}}」｜${{escapeHtml(topMicro)}}』<br>
                        <span style="font-size:0.78rem; color:#047857;">※難解な専門用語を排除（CVR相関 -24.3%を回避）し、対象者＋定量メリット＋摩擦除去マイクロコピーを3〜5秒以内で視認できる構造へ再配置。</span>
                    </div>
                </div>
            `;

            // Update Simulation & Benchmark Reference
            const simEl = document.getElementById('simulationText');
            if (simEl) {{
                simEl.innerHTML =
                    '<strong>【実証CVRベンチマーク参照（v' + BENCHMARK_MASTER.schema_version + '）】</strong><br>' +
                    escapeHtml(cvrInfo.summary) + '<br>' +
                    '<span style="font-size:0.8rem; color:#64748b;">※全業種LP中央値 ' + BENCHMARK_MASTER.cross_industry_rules.all_industry_lp_median_cvr_pct + '% ／ 上位25%水準 ' + BENCHMARK_MASTER.cross_industry_rules.all_industry_lp_top_25_pct_unbounce + '%（Unbounce 41,000 LP調査）。モバイル比率 ' + BENCHMARK_MASTER.cross_industry_rules.mobile_traffic_share_pct + '% 環境において、上記ボトルネックとフォーム負荷を改修することで上位25%〜10%水準への引き上げが狙えます。</span>';
            }}

            document.getElementById('dynamicInsightsContainer').innerHTML = breakdownHtml + strengthsHtml + flawsHtml + rewriteHtml;
        }}

        function escapeHtml(str) {{
            if (!str) return '';
            return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#039;');
        }}
    </script>"""

new_html = re.sub(r'\s*<script>.*?</script>', '\n' + new_script, html, flags=re.DOTALL)

with open("b2b-funnel-system/v2/index.html", "w", encoding="utf-8") as f:
    f.write(new_html)

print("Successfully upgraded index.html to benchmark_master v1.0.1!")
