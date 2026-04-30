from datetime import datetime
import json

from utils.db import get_db, log_info

def build_html():
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        SELECT
            r.score,
            r.category,
            r.reasons,
            c.source_name,
            c.url,
            p.page_title,
            p.text,
            c.found_at
        FROM results r
        JOIN candidates c ON r.url = c.url
        JOIN pages p ON r.url = p.url
        WHERE r.score >= 50
          AND r.category NOT IN ('irrelevant', 'expired')
        ORDER BY r.score DESC
    """)

    rows = c.fetchall()
    conn.close()

    items = []

    for row in rows:
        items.append({
            "score": row["score"],
            "category": row["category"],
            "reasons": row["reasons"] or "",
            "source_name": row["source_name"] or "",
            "url": row["url"],
            "page_title": row["page_title"] or "Başlıksız",
            "text": (row["text"] or "")[:500],
            "found_at": row["found_at"] or ""
        })

    items_json = json.dumps(items, ensure_ascii=False)

    html = f"""
<!DOCTYPE html>
<html lang="tr" class="antialiased">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
  <title>Konya Çocuk Radar | Admin Paneli</title>
  
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
  
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {{
      darkMode: 'class',
      theme: {{
        extend: {{
          fontFamily: {{
            sans: ['Inter', 'sans-serif'],
          }},
          colors: {{
            brand: {{
              50: '#eff6ff',
              100: '#dbeafe',
              500: '#3b82f6',
              600: '#2563eb',
              900: '#1e3a8a',
            }}
          }}
        }}
      }}
    }}
  </script>
  
  <script src="https://unpkg.com/lucide@latest"></script>

  <style>
    .card-transition {{
      transition: all 0.2s ease-in-out;
    }}
    .card-transition:hover {{
      transform: translateY(-2px);
      box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05), 0 4px 6px -2px rgba(0, 0, 0, 0.025);
    }}
    .card-later {{
      border-left: 4px solid #eab308;
    }}
    .toast {{
      position: fixed;
      bottom: 24px;
      right: 24px;
      background: #1e293b;
      color: white;
      padding: 12px 24px;
      border-radius: 8px;
      font-size: 14px;
      font-weight: 500;
      box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
      z-index: 50;
      opacity: 0;
      transform: translateY(10px);
      transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
      pointer-events: none;
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .toast.show {{
      opacity: 1;
      transform: translateY(0);
    }}
    
    /* Custom Scrollbar */
    ::-webkit-scrollbar {{ width: 8px; height: 8px; }}
    ::-webkit-scrollbar-track {{ background: transparent; }}
    ::-webkit-scrollbar-thumb {{ background: #cbd5e1; border-radius: 4px; }}
    .dark ::-webkit-scrollbar-thumb {{ background: #475569; }}

    /* Welcome Modal Styles */
    #welcomeModal {{ transition: opacity 0.4s ease; }}
    #modalContent {{ transition: transform 0.4s cubic-bezier(0.34, 1.56, 0.64, 1); }}
  </style>
</head>

<body class="bg-[#f8fafc] dark:bg-[#0f172a] text-slate-900 dark:text-slate-100 transition-colors duration-200 min-h-screen">

  <div id="welcomeModal" class="fixed inset-0 z-[100] flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-md opacity-0 pointer-events-none">
    <div id="modalContent" class="bg-white dark:bg-[#1e293b] rounded-3xl shadow-2xl max-w-md w-full p-8 transform scale-90 relative border border-white/20">
      <div class="flex flex-col items-center text-center">
        <div class="bg-brand-50 dark:bg-brand-900/30 p-4 rounded-2xl mb-6 shadow-inner">
          <i data-lucide="sparkles" class="w-10 h-10 text-brand-600 fill-brand-500/20"></i>
        </div>
        <h2 class="text-2xl font-bold text-slate-900 dark:text-white mb-4">Hoş Geldin Büşra! 🌟</h2>
        <p class="text-slate-600 dark:text-slate-300 leading-relaxed mb-8">
          Konya Çocuk Aktivite Radarı senin dokunuşunla hayat buluyor. Bir çocuğun tebessümüne ve bir ailenin en güzel anısına vesile olmak paha biçilemez bir değer. <br><br>
          <span class="font-semibold text-brand-600">Vizyonun ve emeğinle harika bir iş çıkarıyorsun.</span> Seninle gurur duyuyorum!
        </p>
        <button onclick="closeWelcomeModal()" class="w-full bg-brand-600 hover:bg-brand-700 text-white font-bold py-4 rounded-2xl transition-all shadow-lg shadow-brand-500/30 active:scale-95">
          Hadi Harikalar Yaratalım ✨
        </button>
      </div>
    </div>
  </div>

  <header class="bg-white dark:bg-[#1e293b] border-b border-slate-200 dark:border-slate-800 sticky top-0 z-40">
    <div class="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
      <div class="flex items-center gap-3">
        <div class="bg-brand-600 text-white p-2 rounded-lg">
          <i data-lucide="radar" class="w-5 h-5"></i>
        </div>
        <div>
          <h1 class="text-lg font-semibold leading-tight">Konya Çocuk Aktivite Radarı</h1>
          <p class="text-xs text-slate-500 dark:text-slate-400 font-medium">İçerik Yönetim Paneli</p>
        </div>
      </div>
      
      <div class="flex items-center gap-4">
        <div class="hidden sm:flex items-center text-xs font-medium text-slate-400 dark:text-slate-500 italic tracking-wide">
          designed for my dear wife, Büşra <i data-lucide="heart" class="w-3.5 h-3.5 mx-1 text-red-400 fill-red-400 drop-shadow-sm"></i>
        </div>
        
        <div class="h-4 w-px bg-slate-200 dark:bg-slate-700 hidden sm:block"></div>
        
        <button id="darkModeToggle" class="p-2 text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white rounded-lg hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors">
          <i data-lucide="moon" id="themeIcon" class="w-5 h-5"></i>
        </button>
      </div>
    </div>
  </header>

  <main class="max-w-6xl mx-auto px-6 py-8">
    
    <div class="flex flex-col md:flex-row justify-between items-start md:items-center mb-8 gap-4">
      <div>
        <h2 class="text-2xl font-bold tracking-tight">İçerik Havuzu</h2>
        <p class="text-slate-500 dark:text-slate-400 mt-1 text-sm flex items-center gap-2">
          <i data-lucide="refresh-cw" class="w-4 h-4"></i>
          Son güncelleme: {datetime.now().strftime("%d.%m.%Y %H:%M")}
        </p>
      </div>
      <div class="bg-white dark:bg-[#1e293b] border border-slate-200 dark:border-slate-700 rounded-lg px-4 py-2 text-sm font-medium flex items-center gap-2 shadow-sm">
        <span class="relative flex h-2.5 w-2.5">
          <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-brand-500 opacity-75"></span>
          <span class="relative inline-flex rounded-full h-2.5 w-2.5 bg-brand-600"></span>
        </span>
        <span id="itemCount" class="font-bold text-brand-600 dark:text-brand-400">{len(items)}</span> yeni aday
      </div>
    </div>

    <div class="bg-white dark:bg-[#1e293b] border border-slate-200 dark:border-slate-800 rounded-xl p-5 mb-8 shadow-sm">
      <div class="flex items-center gap-2 mb-4 text-slate-800 dark:text-slate-200">
        <i data-lucide="zap" class="w-5 h-5 text-brand-500"></i>
        <h3 class="font-semibold text-sm">Hızlı Fırsat Radarı</h3>
      </div>
      <div class="flex flex-wrap gap-3">
        <a href="https://www.trendyol.com/sr?q=%C3%A7ocuk%20kampanya" target="_blank" class="flex items-center gap-2 px-3 py-1.5 text-xs font-medium border border-slate-200 dark:border-slate-700 rounded-md hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors">
          <i data-lucide="shopping-bag" class="w-3.5 h-3.5"></i> Trendyol Çocuk
        </a>
        <a href="https://www.trendyol.com/sr?q=oyuncak%20kampanya" target="_blank" class="flex items-center gap-2 px-3 py-1.5 text-xs font-medium border border-slate-200 dark:border-slate-700 rounded-md hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors">
          <i data-lucide="toy-brick" class="w-3.5 h-3.5"></i> Trendyol Oyuncak
        </a>
        <a href="https://www.lcwaikiki.com/tr-TR/TR/kampanyalar" target="_blank" class="flex items-center gap-2 px-3 py-1.5 text-xs font-medium border border-slate-200 dark:border-slate-700 rounded-md hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors">
          <i data-lucide="shirt" class="w-3.5 h-3.5"></i> LCW
        </a>
        <a href="https://www.hepsiburada.com/ara?q=anne%20bebek%20kampanya" target="_blank" class="flex items-center gap-2 px-3 py-1.5 text-xs font-medium border border-slate-200 dark:border-slate-700 rounded-md hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors">
          <i data-lucide="baby" class="w-3.5 h-3.5"></i> Hepsiburada
        </a>
        <a href="https://www.migros.com.tr/kampanyalar/anne-bebek-oyuncak-c-7a" target="_blank" class="flex items-center gap-2 px-3 py-1.5 text-xs font-medium border border-slate-200 dark:border-slate-700 rounded-md hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors">
          <i data-lucide="shopping-cart" class="w-3.5 h-3.5"></i> Migros
        </a>
      </div>
    </div>

    <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
      <div class="bg-white dark:bg-[#1e293b] rounded-xl p-5 border border-slate-200 dark:border-slate-800 shadow-sm flex items-center justify-between">
        <div>
          <div class="text-xs font-medium text-slate-500 mb-1 uppercase tracking-wider">Toplam</div>
          <div id="statTotal" class="text-2xl font-bold text-slate-800 dark:text-white">{len(items)}</div>
        </div>
        <div class="bg-slate-50 dark:bg-slate-800 p-2 rounded-lg text-slate-400">
          <i data-lucide="layers" class="w-5 h-5"></i>
        </div>
      </div>
      <div class="bg-white dark:bg-[#1e293b] rounded-xl p-5 border border-slate-200 dark:border-slate-800 shadow-sm flex items-center justify-between">
        <div>
          <div class="text-xs font-medium text-slate-500 mb-1 uppercase tracking-wider">Etkinlik</div>
          <div id="statEvent" class="text-2xl font-bold text-slate-800 dark:text-white">0</div>
        </div>
        <div class="bg-indigo-50 dark:bg-indigo-900/30 p-2 rounded-lg text-indigo-500">
          <i data-lucide="calendar-check" class="w-5 h-5"></i>
        </div>
      </div>
      <div class="bg-white dark:bg-[#1e293b] rounded-xl p-5 border border-slate-200 dark:border-slate-800 shadow-sm flex items-center justify-between">
        <div>
          <div class="text-xs font-medium text-slate-500 mb-1 uppercase tracking-wider">Kampanya</div>
          <div id="statCampaign" class="text-2xl font-bold text-slate-800 dark:text-white">0</div>
        </div>
        <div class="bg-emerald-50 dark:bg-emerald-900/30 p-2 rounded-lg text-emerald-500">
          <i data-lucide="tags" class="w-5 h-5"></i>
        </div>
      </div>
      <div class="bg-white dark:bg-[#1e293b] rounded-xl p-5 border border-slate-200 dark:border-slate-800 shadow-sm flex items-center justify-between">
        <div>
          <div class="text-xs font-medium text-slate-500 mb-1 uppercase tracking-wider">Sonra Bak</div>
          <div id="statLater" class="text-2xl font-bold text-slate-800 dark:text-white">0</div>
        </div>
        <div class="bg-amber-50 dark:bg-amber-900/30 p-2 rounded-lg text-amber-500">
          <i data-lucide="clock" class="w-5 h-5"></i>
        </div>
      </div>
    </div>

    <div class="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-6">
      
      <div class="inline-flex bg-slate-200/50 dark:bg-slate-800/50 p-1 rounded-lg border border-slate-200 dark:border-slate-700">
        <button data-filter="all" class="filter-btn flex items-center gap-2 px-4 py-1.5 rounded-md text-sm font-medium transition-all">
          <i data-lucide="layout-grid" class="w-4 h-4"></i> Tümü
        </button>
        <button data-filter="event" class="filter-btn flex items-center gap-2 px-4 py-1.5 rounded-md text-sm font-medium transition-all text-slate-500 hover:text-slate-900 dark:hover:text-white">
          <i data-lucide="calendar" class="w-4 h-4"></i> Etkinlik
        </button>
        <button data-filter="campaign" class="filter-btn flex items-center gap-2 px-4 py-1.5 rounded-md text-sm font-medium transition-all text-slate-500 hover:text-slate-900 dark:hover:text-white">
          <i data-lucide="tag" class="w-4 h-4"></i> Kampanya
        </button>
        <button data-filter="later" class="filter-btn flex items-center gap-2 px-4 py-1.5 rounded-md text-sm font-medium transition-all text-slate-500 hover:text-slate-900 dark:hover:text-white">
          <i data-lucide="clock" class="w-4 h-4"></i> Sonra Bak
        </button>
      </div>

      <div class="flex items-center gap-2">
        <button id="showHiddenBtn" class="flex items-center gap-2 text-sm font-medium text-slate-600 dark:text-slate-300 bg-white dark:bg-[#1e293b] border border-slate-300 dark:border-slate-700 px-4 py-1.5 rounded-lg hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors">
          <i data-lucide="eye" class="w-4 h-4"></i> Gizlenenler
        </button>
        <button id="resetMarksBtn" class="flex items-center gap-2 text-sm font-medium text-red-600 dark:text-red-400 bg-white dark:bg-[#1e293b] border border-slate-300 dark:border-slate-700 px-4 py-1.5 rounded-lg hover:bg-red-50 dark:hover:border-red-900/50 transition-colors">
          <i data-lucide="rotate-ccw" class="w-4 h-4"></i> Sıfırla
        </button>
      </div>
    </div>

    <div id="cardsContainer" class="space-y-4"></div>
  </main>

  <div id="toast" class="toast">
    <i data-lucide="check-circle" class="w-5 h-5 text-emerald-400"></i>
    <span>Bağlantı kopyalandı</span>
  </div>

  <script>
    lucide.createIcons();
    const storagePrefix = "kcr_status_";
    const itemsData = {items_json};
    let currentFilter = localStorage.getItem("kcr_filter") || "all";

    // Modal Logic
    function openWelcomeModal() {{
      const modal = document.getElementById('welcomeModal');
      const content = document.getElementById('modalContent');
      
      // Her defasında göstermek istemezsen alttaki satırın başındaki // işaretini sil:
      // if (sessionStorage.getItem('welcome_shown')) return;

      modal.classList.remove('pointer-events-none', 'opacity-0');
      modal.classList.add('opacity-100');
      
      content.classList.remove('scale-90');
      content.classList.add('scale-100');
    }}

    function closeWelcomeModal() {{
      const modal = document.getElementById('welcomeModal');
      const content = document.getElementById('modalContent');
      
      modal.classList.remove('opacity-100');
      modal.classList.add('opacity-0');
      
      content.classList.remove('scale-100');
      content.classList.add('scale-90');
      
      setTimeout(() => modal.classList.add('pointer-events-none'), 400);
      sessionStorage.setItem('welcome_shown', 'true');
    }}

    function getStatus(url) {{ return localStorage.getItem(storagePrefix + url); }}
    
    function setStatus(url, status) {{
      localStorage.setItem(storagePrefix + url, status);
      renderCards();
    }}

    function resetAllStatus() {{
      if (!confirm("Tüm okundu/paylaşıldı işaretleri silinsin mi?")) return;
      Object.keys(localStorage).forEach(key => {{
        if (key.startsWith(storagePrefix)) localStorage.removeItem(key);
      }});
      renderCards();
    }}

    function escapeHtml(str) {{
      if (!str) return "";
      return String(str).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    }}

    function escapeAttr(str) {{
      if (!str) return "";
      return String(str).replace(/&/g, "&amp;").replace(/"/g, "&quot;");
    }}

    function getCategoryData(cat) {{
      const data = {{
        event: {{ label: "Etkinlik", icon: "calendar", colorClass: "bg-indigo-50 text-indigo-700 ring-indigo-600/20 dark:bg-indigo-400/10 dark:text-indigo-400 dark:ring-indigo-400/30" }},
        campaign: {{ label: "Kampanya", icon: "tag", colorClass: "bg-emerald-50 text-emerald-700 ring-emerald-600/20 dark:bg-emerald-400/10 dark:text-emerald-400 dark:ring-emerald-400/30" }},
        place: {{ label: "Mekan", icon: "map-pin", colorClass: "bg-blue-50 text-blue-700 ring-blue-600/20 dark:bg-blue-400/10 dark:text-blue-400 dark:ring-blue-400/30" }},
        family: {{ label: "Aile", icon: "users", colorClass: "bg-purple-50 text-purple-700 ring-purple-600/20 dark:bg-purple-400/10 dark:text-purple-400 dark:ring-purple-400/30" }}
      }};
      return data[cat] || {{ label: cat, icon: "file-text", colorClass: "bg-slate-50 text-slate-700 ring-slate-600/20 dark:bg-slate-400/10 dark:text-slate-400 dark:ring-slate-400/30" }};
    }}

    function scoreBadge(score) {{
      let colorClass = score >= 80 ? "bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400" :
                       score >= 65 ? "bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-400" :
                       "bg-slate-100 text-slate-800 dark:bg-slate-800 dark:text-slate-400";
      
      return `<span class="inline-flex items-center px-2 py-1 rounded-md text-xs font-bold ${{colorClass}}">${{score}} / 100</span>`;
    }}

    function updateStats() {{
      document.getElementById("statTotal").innerText = itemsData.length;
      document.getElementById("statEvent").innerText = itemsData.filter(i => i.category === "event").length;
      document.getElementById("statCampaign").innerText = itemsData.filter(i => i.category === "campaign").length;
      document.getElementById("statLater").innerText = itemsData.filter(i => getStatus(i.url) === "later").length;
      document.getElementById("itemCount").innerText = itemsData.length;
    }}

    function renderCards() {{
      const container = document.getElementById("cardsContainer");

      const filteredItems = itemsData.filter(item => {{
        const status = getStatus(item.url);
        if (currentFilter === "later") return status === "later";
        if (currentFilter !== "all" && item.category !== currentFilter) return false;
        if (status === "read" || status === "shared") return false;
        return true;
      }});

      if (filteredItems.length === 0) {{
        container.innerHTML = `
          <div class="bg-white dark:bg-[#1e293b] rounded-xl p-12 text-center border border-slate-200 dark:border-slate-800">
            <div class="mx-auto w-12 h-12 bg-slate-100 dark:bg-slate-800 rounded-full flex items-center justify-center mb-4">
              <i data-lucide="inbox" class="w-6 h-6 text-slate-400"></i>
            </div>
            <h3 class="text-sm font-medium text-slate-900 dark:text-white">Görüntülenecek içerik yok</h3>
            <p class="text-sm text-slate-500 mt-1">Farklı bir filtre seçin veya sistemi tekrar çalıştırın.</p>
          </div>
        `;
        lucide.createIcons();
        updateStats();
        highlightActiveFilter();
        return;
      }}

      let html = "";
      for (let item of filteredItems) {{
        const status = getStatus(item.url);
        const laterClass = status === "later" ? "card-later" : "";
        const safeUrlJs = JSON.stringify(item.url);
        const shortText = (item.text || "").substring(0, 350);
        const catData = getCategoryData(item.category);

        html += `
          <div class="bg-white dark:bg-[#1e293b] border border-slate-200 dark:border-slate-800 rounded-xl p-6 shadow-sm card-transition ${{laterClass}}">
            <div class="flex justify-between items-start mb-3">
              <div class="flex items-center gap-3">
                <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs font-medium ring-1 ring-inset ${{catData.colorClass}}">
                  <i data-lucide="${{catData.icon}}" class="w-3.5 h-3.5"></i> ${{catData.label}}
                </span>
                <span class="text-xs text-slate-500 flex items-center gap-1">
                  <i data-lucide="globe" class="w-3.5 h-3.5"></i> ${{escapeHtml(item.source_name)}}
                </span>
              </div>
              ${{scoreBadge(item.score)}}
            </div>

            <h2 class="text-xl font-bold mb-2 text-slate-900 dark:text-white leading-tight">
              ${{escapeHtml(item.page_title)}}
            </h2>
            <p class="text-sm text-slate-600 dark:text-slate-300 leading-relaxed mb-4">
              ${{escapeHtml(shortText)}}…
            </p>

            <div class="bg-slate-50 dark:bg-slate-800/50 border border-slate-100 dark:border-slate-700/50 rounded-lg p-3 mb-5 flex items-start gap-2 text-sm text-slate-700 dark:text-slate-300">
              <i data-lucide="lightbulb" class="w-4 h-4 text-amber-500 mt-0.5 shrink-0"></i>
              <span><span class="font-semibold">Neden seçildi?</span> ${{escapeHtml(item.reasons)}}</span>
            </div>

            <div class="flex flex-wrap items-center gap-2 pt-2 border-t border-slate-100 dark:border-slate-800">
              <a href="${{escapeAttr(item.url)}}" target="_blank" class="inline-flex items-center gap-2 bg-slate-900 text-white dark:bg-white dark:text-slate-900 px-4 py-2 rounded-lg text-sm font-medium hover:bg-slate-800 dark:hover:bg-slate-100 transition-colors">
                <i data-lucide="external-link" class="w-4 h-4"></i> Kaynağa Git
              </a>
              <button onclick='copyToClipboard(${{safeUrlJs}})' class="inline-flex items-center gap-2 bg-white dark:bg-[#1e293b] border border-slate-300 dark:border-slate-600 text-slate-700 dark:text-slate-200 px-4 py-2 rounded-lg text-sm font-medium hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors">
                <i data-lucide="copy" class="w-4 h-4"></i> Kopyala
              </button>
              <div class="flex-1"></div>
              <div class="flex items-center gap-2">
                <button onclick='setStatus(${{safeUrlJs}}, "later")' class="inline-flex items-center justify-center w-9 h-9 rounded-lg border border-amber-200 text-amber-600 bg-amber-50 hover:bg-amber-100 dark:border-amber-900 dark:bg-amber-900/20 dark:text-amber-500 dark:hover:bg-amber-900/40 transition-colors" title="Sonra Bak">
                  <i data-lucide="clock" class="w-4 h-4"></i>
                </button>
                <button onclick='setStatus(${{safeUrlJs}}, "read")' class="inline-flex items-center justify-center w-9 h-9 rounded-lg border border-blue-200 text-blue-600 bg-blue-50 hover:bg-blue-100 dark:border-blue-900 dark:bg-blue-900/20 dark:text-blue-500 dark:hover:bg-blue-900/40 transition-colors" title="Okundu İşaretle">
                  <i data-lucide="check" class="w-4 h-4"></i>
                </button>
                <button onclick='setStatus(${{safeUrlJs}}, "shared")' class="inline-flex items-center gap-2 border border-emerald-200 text-emerald-700 bg-emerald-50 px-4 py-2 rounded-lg text-sm font-medium hover:bg-emerald-100 dark:border-emerald-900 dark:bg-emerald-900/20 dark:text-emerald-500 dark:hover:bg-emerald-900/40 transition-colors">
                  <i data-lucide="share" class="w-4 h-4"></i> Paylaşıldı
                </button>
              </div>
            </div>
          </div>
        `;
      }}

      container.innerHTML = html;
      lucide.createIcons();
      updateStats();
      highlightActiveFilter();
    }}

    function copyToClipboard(text) {{
      navigator.clipboard.writeText(text);
      const toast = document.getElementById("toast");
      toast.classList.add("show");
      setTimeout(() => toast.classList.remove("show"), 2000);
    }}

    function highlightActiveFilter() {{
      document.querySelectorAll(".filter-btn").forEach(btn => {{
        const val = btn.dataset.filter;
        btn.className = "filter-btn flex items-center gap-2 px-4 py-1.5 rounded-md text-sm font-medium transition-all text-slate-500 hover:text-slate-900 dark:hover:text-white";
        if (val === currentFilter) {{
          btn.className = "filter-btn flex items-center gap-2 px-4 py-1.5 rounded-md text-sm font-medium transition-all bg-white dark:bg-[#1e293b] shadow text-slate-900 dark:text-white";
        }}
      }});
    }}

    function setFilter(filter) {{
      currentFilter = filter;
      localStorage.setItem("kcr_filter", filter);
      renderCards();
    }}

    function showHidden() {{
      const hidden = itemsData.filter(item => {{
        const status = getStatus(item.url);
        return status === "read" || status === "shared";
      }});

      if (hidden.length === 0) {{
        alert("Gizlenmiş (Okundu/Paylaşıldı) içerik bulunmuyor.");
        return;
      }}

      let html = "";
      for (let item of hidden) {{
        const status = getStatus(item.url);
        const catData = getCategoryData(item.category);
        html += `
          <div class="bg-white dark:bg-[#1e293b] rounded-xl shadow-sm p-4 opacity-75 border-l-4 border-slate-400 dark:border-slate-600 mb-3 flex items-center justify-between">
            <div>
              <div class="flex items-center gap-2 mb-1">
                <span class="text-xs font-semibold uppercase text-slate-500">${{catData.label}}</span>
                <span class="text-xs text-slate-400">• ${{status === "read" ? "Okundu" : "Paylaşıldı"}}</span>
              </div>
              <h3 class="font-medium text-sm text-slate-800 dark:text-slate-200">${{escapeHtml(item.page_title)}}</h3>
            </div>
            <a href="${{escapeAttr(item.url)}}" target="_blank" class="p-2 text-slate-400 hover:text-brand-500">
              <i data-lucide="external-link" class="w-4 h-4"></i>
            </a>
          </div>
        `;
      }}

      const container = document.getElementById("cardsContainer");
      container.innerHTML = `
        <div class="mb-4 flex items-center justify-between">
          <h3 class="font-semibold text-slate-700 dark:text-slate-300">Geçmiş İçerikler (${{hidden.length}})</h3>
          <button onclick="renderCards()" class="text-sm text-brand-600 hover:underline">Geri Dön</button>
        </div>
        ${{html}}
      `;
      lucide.createIcons();
    }}

    document.addEventListener("DOMContentLoaded", () => {{
      document.querySelectorAll(".filter-btn").forEach(btn => {{
        btn.addEventListener("click", () => setFilter(btn.dataset.filter));
      }});

      document.getElementById("showHiddenBtn").addEventListener("click", showHidden);
      document.getElementById("resetMarksBtn").addEventListener("click", resetAllStatus);

      // Dark Mode Logic
      const darkToggle = document.getElementById("darkModeToggle");
      const themeIcon = document.getElementById("themeIcon");

      function updateThemeIcon(isDark) {{
        const iconNode = document.createElement('i');
        iconNode.setAttribute('data-lucide', isDark ? 'sun' : 'moon');
        iconNode.id = 'themeIcon';
        iconNode.className = 'w-5 h-5';
        themeIcon.parentNode.replaceChild(iconNode, document.getElementById('themeIcon'));
        lucide.createIcons();
      }}

      if (localStorage.getItem("darkMode") === "true") {{
        document.documentElement.classList.add("dark");
        updateThemeIcon(true);
      }}

      darkToggle.addEventListener("click", () => {{
        const isDark = document.documentElement.classList.toggle("dark");
        localStorage.setItem("darkMode", isDark);
        updateThemeIcon(isDark);
      }});

      // Show modal on load
      setTimeout(openWelcomeModal, 500);
      renderCards();
    }});
  </script>
</body>
</html>
"""

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

    log_info(f"index.html oluşturuldu. Toplam aday: {len(items)}")

if __name__ == "__main__":
    build_html()