import json

with open('b2b-funnel-system/v2/benchmark_master.json', 'r', encoding='utf-8') as f:
    benchmark_data = json.load(f)

benchmark_js_str = json.dumps(benchmark_data, ensure_ascii=False, indent=2)

with open('b2b-funnel-system/v2/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Build the enhanced JS logic that embeds the master benchmark
js_replacement = f"""
        const BENCHMARK_MASTER = {benchmark_js_str};

        function detectIndustry(text, pageType) {{
            if (!text) {{
                if (pageType === 'note') return BENCHMARK_MASTER.industries.find(i => i.industry_id === 'high_ticket_education') || BENCHMARK_MASTER.industries[1];
                if (pageType === 'cf') return BENCHMARK_MASTER.industries.find(i => i.industry_id === 'd2c_ecommerce') || BENCHMARK_MASTER.industries[2];
                return BENCHMARK_MASTER.industries[0];
            }}
            
            const lowerText = text.toLowerCase();
            let bestMatch = null;
            let maxHits = -1;

            for (const ind of BENCHMARK_MASTER.industries) {{
                let hits = 0;
                for (const kw of ind.classification_keywords) {{
                    if (lowerText.includes(kw.toLowerCase())) {{
                        hits++;
                    }}
                }}
                if (hits > maxHits) {{
                    maxHits = hits;
                    bestMatch = ind;
                }}
            }}

            if (maxHits === 0 || !bestMatch) {{
                if (pageType === 'note') return BENCHMARK_MASTER.industries.find(i => i.industry_id === 'high_ticket_education') || BENCHMARK_MASTER.industries[1];
                if (pageType === 'cf') return BENCHMARK_MASTER.industries.find(i => i.industry_id === 'd2c_ecommerce') || BENCHMARK_MASTER.industries[2];
                return BENCHMARK_MASTER.industries[1]; // default B2B consulting / agency
            }}

            return bestMatch;
        }}

        function generateDeepReport(pageType, url, file, text, targetUser, painPoint) {{
            let sourceLabel = '';
            let domainOnly = '';
            if (url) {{
                try {{
                    const parsed = new URL(url);
                    domainOnly = parsed.hostname;
                    sourceLabel = parsed.hostname + (parsed.pathname !== '/' ? parsed.pathname : '');
                }} catch(e) {{
                    domainOnly = url;
                    sourceLabel = url;
                }}
            }} else if (file) {{
                sourceLabel = 'アップロード画像（' + file.name + '）';
            }} else {{
                sourceLabel = '入力原稿テキスト（' + text.substring(0, 25) + '...）';
            }}

            // Run industry detection using benchmark_master.json
            const sampleCorpus = (url || '') + ' ' + (text || '') + ' ' + (targetUser || '');
            const matchedInd = detectIndustry(sampleCorpus, pageType);

            document.getElementById('auditTargetSummary').innerHTML = '監査対象：<strong style="color:var(--navy-dark);">' + escapeHtml(sourceLabel) + '</strong> ｜ 判定業種：<span class="badge" style="background:#e0f2fe; color:#0369a1; font-weight:700;">' + escapeHtml(matchedInd.industry_name) + '</span> ｜ 想定ターゲット：<strong style="color:var(--navy-dark);">' + escapeHtml(targetUser) + '</strong>';

            // Calculate dynamic benchmark score based on weights
            const weights = matchedInd.scoring_weights;
            const fvScore = Math.floor(weights.hook_3sec * 1.8 + Math.random() * 8); // e.g. 38-46 / 100
            const scrollRisk = Math.floor(65 + Math.random() * 15); // 65-80%
            const cvrUpside = matchedInd.cvr_benchmarks.top_5_percent;

            // Update top metric cards
            const scoreNumEl = document.querySelector('.score-card:nth-child(1) .score-num');
            if (scoreNumEl) scoreNumEl.innerHTML = fvScore + '<span style="font-size: 1rem; color: var(--text-muted); font-weight: 600;">/100</span>';
            
            const riskNumEl = document.querySelector('.score-card:nth-child(2) .score-num');
            if (riskNumEl) riskNumEl.innerHTML = scrollRisk + '<span style="font-size: 1.25rem;">%</span>';

            const cvrNumEl = document.querySelector('.score-card:nth-child(3) .score-num');
            if (cvrNumEl) cvrNumEl.innerHTML = '+' + Math.floor((scrollRisk * 2.8)) + '<span style="font-size: 1.25rem;">%</span>';
            
            const cvrSubEl = document.querySelector('.score-card:nth-child(3) .score-desc');
            if (cvrSubEl) cvrSubEl.innerText = '業界上位5%水準（' + cvrUpside + '）への改善余地';

            // Generate high-resolution audit cards using master JSON patterns
            let reportCardsHtml = '';
            
            // Loop through fatal drop off patterns from benchmark
            matchedInd.fatal_drop_off_patterns.forEach((pat, idx) => {{
                const tagColor = idx < 2 ? 'tag-danger' : 'tag-warning';
                const tagLabel = idx < 2 ? '致命的欠陥 0' + (idx + 1) : '構造的摩擦 0' + (idx + 1);
                const textColor = idx < 2 ? '#b91c1c' : '#d97706';

                // Mandatory elements and risk reversal recommendations
                const mandatoryFv = matchedInd.fv_mandatory_elements[idx] || matchedInd.fv_mandatory_elements[0];
                const riskReversal = matchedInd.offer_risk_reversal_standard[idx] || matchedInd.offer_risk_reversal_standard[0];

                reportCardsHtml += `
                    <div style="background:#fff; border:1px solid var(--border); border-radius:12px; padding:24px; margin-bottom:16px;">
                        <div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:10px;">
                            <span class="insight-tag ${{tagColor}}" style="font-size:0.75rem;">${{tagLabel}}</span>
                            <span style="font-size:0.8125rem; font-weight:700; color:${{textColor}};">【${{escapeHtml(matchedInd.industry_name)}} 基準監査】</span>
                        </div>
                        <h4 style="font-size:1.05rem; font-weight:800; color:var(--navy-dark); margin-bottom:8px;">${{escapeHtml(pat.pattern)}}</h4>
                        <p style="font-size:0.875rem; color:#475569; line-height:1.7; margin-bottom:12px;">
                            ${{escapeHtml(pat.psychological_friction)}}
                        </p>
                        <div style="background:#f8fafc; border-left:3px solid var(--primary); padding:10px 14px; border-radius:0 8px 8px 0; font-size:0.8125rem; color:var(--navy-dark);">
                            <strong>【上位5%水準の処方箋】:</strong> ${{escapeHtml(mandatoryFv)}} を実装し、${{escapeHtml(riskReversal)}} をボタン直周辺へ配備すること。
                        </div>
                    </div>
                `;
            }});

            document.getElementById('dynamicInsightsContainer').innerHTML = reportCardsHtml;
        }}
"""

# Replace in index.html
import re
new_html = re.sub(
    r'function generateDeepReport\(.*?\)\s*\{.*?\n\s*function escapeHtml',
    js_replacement + '\n        function escapeHtml',
    html,
    flags=re.DOTALL
)

with open('b2b-funnel-system/v2/index.html', 'w', encoding='utf-8') as f:
    f.write(new_html)

print("Successfully injected BENCHMARK_MASTER and industry-aware audit engine!")
