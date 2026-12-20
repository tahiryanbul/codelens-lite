"""Uygulamanın ortak görünümü: CSS ve başlık. Sabit metindir, kullanıcı verisi içermez."""

from __future__ import annotations

# Kart görünümü alacak container anahtarlarının öneki: st.container(key="cl-card-...")
CARD_KEY = "cl-card-"

STYLE = """
<style>
.stApp {background: #EEF1F6;}
.stMainBlockContainer {padding-top: 4.5rem; max-width: 1360px;}
[class*="st-key-cl-card-"] {background: #FFFFFF; border-radius: 16px; padding: 20px 22px;
  box-shadow: 0 1px 2px rgba(20, 33, 61, 0.06); border: 1px solid #E6EAF1;}
.st-key-cl-card-warn {background: #FFF4EC; border-color: #F6C9A8;}
.st-key-cl-card-warn [data-testid="stMetricLabel"] p,
.st-key-cl-card-warn [data-testid="stMetricValue"] {color: #9A3B08;}
.st-key-cl-card-ai {background: #F3F6FB; border-color: #D6DEEC;}
.st-key-cl-card-ai h3::before {content: "✦"; color: #D9580D; margin-right: 10px;}
[data-testid="stMetric"] {background: transparent;}
[data-testid="stMetricLabel"] p {font-size: 0.85rem; font-weight: 600; color: #5A6780;}
[data-testid="stMetricValue"] {font-size: 2.1rem; font-weight: 800; color: #1B2A47;}
h1, h2, h3 {letter-spacing: -0.01em;}

/* Ana menü: büyük sekmeler (Streamlit 1.68: role="tablist", data-testid="stTab") */
[role="tablist"] {gap: 6px; background: #FFFFFF; padding: 6px; border-radius: 14px; border: 0;
  width: fit-content; box-shadow: 0 1px 2px rgba(20, 33, 61, 0.06); margin-bottom: 18px;}
[data-testid="stTab"] {height: 46px; padding: 0 22px; border-radius: 10px; display: flex;
  align-items: center; background: transparent;}
[data-testid="stTab"] p {font-size: 1rem; font-weight: 600; color: #1B2A47;}
[data-testid="stTab"]:hover {background: #F4F6FA;}
[data-testid="stTab"][aria-selected="true"] {background: #D9580D;}
[data-testid="stTab"][aria-selected="true"] p {color: #FFFFFF;}
.react-aria-SelectionIndicator {display: none;}
/* Rapor içindeki sekmeler: daha küçük, lacivert */
.st-key-cl-card-report [role="tablist"] {background: #EEF1F6; box-shadow: none;}
.st-key-cl-card-report [data-testid="stTab"] {height: 40px; padding: 0 18px;}
.st-key-cl-card-report [data-testid="stTab"] p {font-size: 0.92rem;}
.st-key-cl-card-report [data-testid="stTab"][aria-selected="true"] {background: #14213D;}

/* Başlık */
.cl-top {display: flex; align-items: center; gap: 14px; background: #14213D; border-radius: 16px;
  padding: 18px 24px; margin-bottom: 16px; flex-wrap: wrap;}
.cl-logo {width: 44px; height: 44px; border-radius: 12px; background: #D9580D; display: flex;
  align-items: center; justify-content: center; flex: none;}
.cl-brand {color: #FFFFFF; font-size: 1.5rem; font-weight: 800; line-height: 1.1;}
.cl-brand span {color: #FF9A52;}
.cl-tagline {color: #C9D3E6; font-size: 0.92rem; margin-top: 2px;}
.cl-top-chips {margin-left: auto; display: flex; gap: 8px; flex-wrap: wrap;}
.cl-chip {background: #1E2E52; color: #DCE3F0; border-radius: 999px; padding: 5px 12px;
  font-size: 0.8rem; font-weight: 500;}

/* Ortak parçalar */
.cl-pill {display: inline-block; padding: 3px 11px; border-radius: 999px; font-size: 0.8rem;
  font-weight: 700; white-space: nowrap;}
.cl-pills {display: flex; gap: 8px; flex-wrap: wrap;}
.cl-mono {font-family: "JetBrains Mono", "Source Code Pro", ui-monospace, monospace;
  font-size: 0.9rem; color: #1B2A47; word-break: break-all;}
.cl-sub {font-size: 0.78rem; color: #5A6780;}
.cl-eyebrow {font-size: 0.8rem; font-weight: 700; color: #5A6780; letter-spacing: 0.04em;}
.cl-score {display: flex; align-items: center; gap: 22px; font-family: inherit;}
.cl-ring {width: 132px; height: 132px; border-radius: 50%; flex: none; display: flex;
  align-items: center; justify-content: center;}
.cl-ring-hole {width: 104px; height: 104px; border-radius: 50%; background: #FFFFFF;
  display: flex; flex-direction: column; align-items: center; justify-content: center;}
.cl-ring-value {font-size: 2.5rem; font-weight: 800; color: #1B2A47; line-height: 1;}
.cl-ring-max {font-size: 0.85rem; color: #5A6780; margin-top: 4px;}
.cl-score-text {display: flex; flex-direction: column; gap: 8px;}
.cl-breakdown {font-size: 0.9rem; line-height: 1.6; color: #1B2A47;}
.cl-neg {color: #B42318;}
.cl-project {font-size: 1rem; margin: -6px 0 12px; color: #5A6780;}
.cl-advice {margin-top: 6px; padding: 12px 14px; border-radius: 10px; background: #FFF4EC;
  font-size: 0.88rem; line-height: 1.5; color: #7A2F06;}

.cl-table-wrap {max-height: 520px; overflow: auto; border: 1px solid #E6EAF1; border-radius: 12px;}
.cl-table {border-collapse: separate; border-spacing: 0; width: 100%; margin: 0;}
.cl-table th, .cl-table td {border: 0; border-bottom: 1px solid #EDF0F5; padding: 10px 14px;
  text-align: left; vertical-align: middle; background: #FFFFFF;}
.cl-table thead th {position: sticky; top: 0; background: #F7F9FC; font-size: 0.78rem;
  color: #5A6780; font-weight: 600; z-index: 1;}
.cl-table tbody tr:last-child th, .cl-table tbody tr:last-child td {border-bottom: 0;}
.cl-cc {display: flex; align-items: center; gap: 10px;}
.cl-cc-badge {min-width: 34px; text-align: center; padding: 2px 0; border-radius: 6px;
  font-weight: 700; font-size: 0.85rem;}
.cl-track {flex: 1; height: 8px; background: #EEF1F6; border-radius: 4px;}
.cl-track div {height: 8px; border-radius: 4px;}

.cl-findings {display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 12px;}
.cl-finding {border: 1px solid #E1E6EF; border-radius: 12px; padding: 14px 16px; display: flex;
  flex-direction: column; gap: 8px; background: #FFFFFF;}
.cl-finding-top {display: flex; justify-content: space-between; align-items: center; gap: 8px;}
.cl-finding-text {font-size: 0.92rem; color: #1B2A47; line-height: 1.45;}

.cl-records {display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 12px; margin-bottom: 8px;}
.cl-record {background: #FFFFFF; border: 1px solid #E1E6EF; border-radius: 14px;
  padding: 14px 16px; display: flex; flex-direction: column; gap: 6px;}
.cl-record-on {border: 2px solid #D9580D;}
.cl-record-top {display: flex; justify-content: space-between; align-items: center; gap: 8px;}
.cl-record-label {font-size: 0.85rem; color: #1B2A47; font-weight: 600;}

</style>
"""

_LOGO = (
    '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" '
    'stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round">'
    '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5 21 21"/></svg>'
)

HEADER = f"""
<div class="cl-top">
  <div class="cl-logo">{_LOGO}</div>
  <div>
    <div class="cl-brand">CodeLens <span>Lite</span></div>
    <div class="cl-tagline">
      Python kod kalitesi ve güvenlik analizi · yüklenen kod çalıştırılmaz
    </div>
  </div>
  <div class="cl-top-chips">
    <span class="cl-chip">Radon</span><span class="cl-chip">Bandit</span>
    <span class="cl-chip">AI önerisi</span><span class="cl-chip">Kalite eşiği: CC ≤ 10</span>
  </div>
</div>
"""
