const MSG_KEY = 'agroai_messages';
const EXPIRY_MS = 24 * 60 * 60 * 1000;
const charts = {};
let msgIdCounter = 0;
let chatMessages, clearBtn;

function clearAllMessages() {
    console.log('Clearing messages...', MSG_KEY);
    localStorage.removeItem(MSG_KEY);
    if (chatMessages) {
        chatMessages.innerHTML = '';
        console.log('Chat cleared');
    } else {
        console.log('chatMessages is null');
    }
}

window.clearAllMessages = clearAllMessages;

function escapeHtml(text) {
    if (typeof text !== 'string') return text;
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

document.addEventListener('DOMContentLoaded', function() {
    const bubbleBtn = document.getElementById('bubble-btn');
    const closeBtn = document.getElementById('close-btn');
    clearBtn = document.getElementById('clear-btn');
    const expandBtn = document.getElementById('expand-btn');
    const chatWindow = document.getElementById('chat-window');
    const chatForm = document.getElementById('chat-form');
    const chatInput = document.getElementById('chat-input');
    chatMessages = document.getElementById('chat-messages');
    const loading = document.getElementById('loading');

    if (clearBtn) {
        clearBtn.addEventListener('click', function() {
            console.log('Clear clicked');
            clearAllMessages();
        });
    }

    function loadMessages() {
        try {
            var stored = localStorage.getItem(MSG_KEY);
            if (!stored) return [];
            var data = JSON.parse(stored);
            var now = Date.now();
            var valid = data.filter(function(m) { return now - m.time < EXPIRY_MS; });
            if (valid.length < data.length) {
                localStorage.setItem(MSG_KEY, JSON.stringify(valid));
            }
            return valid;
        } catch(e) { return []; }
    }

    function saveMessages() {
        var msgs = [];
        document.querySelectorAll('#chat-messages > div[data-msg]').forEach(function(div) {
            var isUser = div.classList.contains('justify-end');
            var contentDiv = div.querySelector('div');
            var time = parseInt(div.getAttribute('data-time')) || Date.now();
            msgs.push({
                text: contentDiv.innerHTML || '',
                sender: isUser ? 'user' : 'ai',
                time: time
            });
        });
        localStorage.setItem(MSG_KEY, JSON.stringify(msgs));
    }

    function renderStoredMessages() {
        var msgs = loadMessages();
        var first = chatMessages.querySelector('.flex');
        if (first && msgs.length === 0) return;
        chatMessages.innerHTML = '';
        msgs.forEach(function(m) {
            appendMessage(m.text, m.sender, m.time, false);
        });
        scrollToBottom();
    }

    function scrollToBottom() {
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    setInterval(function() {
        var msgs = loadMessages();
        if (msgs.length > 0) {
            var toDelete = msgs.filter(function(m) { return Date.now() - m.time >= EXPIRY_MS; });
            if (toDelete.length > 0) {
                var valid = msgs.filter(function(m) { return Date.now() - m.time < EXPIRY_MS; });
                localStorage.setItem(MSG_KEY, JSON.stringify(valid));
                renderStoredMessages();
            }
        }
    }, 60000);

    renderStoredMessages();

    bubbleBtn.addEventListener('click', function() {
        chatWindow.classList.remove('hidden');
        bubbleBtn.classList.add('hidden');
        scrollToBottom();
    });

    closeBtn.addEventListener('click', function() {
        chatWindow.classList.add('hidden');
        chatWindow.classList.remove('expanded');
        bubbleBtn.classList.remove('hidden');
    });

    expandBtn.addEventListener('click', function() {
        chatWindow.classList.toggle('expanded');
        setTimeout(scrollToBottom, 300);
    });

    chatForm.addEventListener('submit', function(e) {
        e.preventDefault();
        var text = chatInput.value.trim();
        if (text) {
            sendMessage(text);
            chatInput.value = '';
        }
    });

    function sendMessage(text) {
        appendMessage(escapeHtml(text), 'user', Date.now(), true);
        loading.classList.remove('hidden');
        scrollToBottom();

        var controller = new AbortController();
        var timeoutId = setTimeout(function() { controller.abort(); }, 120000);

        fetch('/ai/ask', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({message: text}),
            signal: controller.signal
        })
        .then(function(res) {
            clearTimeout(timeoutId);
            var ct = res.headers.get('content-type') || '';
            if (!ct.includes('application/json') && !ct.includes('application/json')) {
                return res.text().then(function(html) {
                    throw new Error('الخادم أعاد صفحة HTML بدلاً من JSON (قد يكون انتهاء مهلة). حاول مرة أخرى.');
                });
            }
            return res.json();
        })
        .then(function(data) {
            loading.classList.add('hidden');
            
            if (data.needs_year) {
                showYearSelector(data.available_years, text);
                return;
            }
            
            console.log('API response:', data);
            
            // Don't escape HTML for AI responses that may contain HTML (charts/tables)
            var response = data.answer || '';
            
            var rowCount = data.data && data.data.rows ? data.data.rows.length : 0;
            console.log('Row count:', rowCount, 'Data:', data.data);
            
if (rowCount > 0) {
                var chartType = detectChartType(data.data, data.sql || (data.data && data.data.sql));
                console.log('Chart type detected:', chartType, 'for', rowCount, 'rows');
                var canvasId = 'chart-' + (++msgIdCounter);
                if (chartType) {
                    response += '<div class="mt-2" style="height:220px;width:100%;"><canvas id="' + canvasId + '"></canvas></div>';
                    // Delay to ensure DOM is updated before rendering chart
                    setTimeout(function() {
                        renderChart(canvasId, data.data, chartType);
                        scrollToBottom();
                    }, 300);
                }
                response += buildTable(data.data.rows);
            } else {
                console.warn('No rows returned! data.data:', data.data);
            }
            
            appendMessage(response || 'No data', 'ai', Date.now(), true);
            setTimeout(scrollToBottom, 50);
        })
        .catch(function(err) {
            clearTimeout(timeoutId);
            loading.classList.add('hidden');
            if (err.name === 'AbortError') {
                appendMessage('⚠️ انتهت مهلة الطلب (أكثر من دقيقتين). جرب سؤالاً أبسط مثل "كم عدد الولايات؟".', 'ai', Date.now(), true);
            } else {
                appendMessage('خطأ: ' + err.message, 'ai', Date.now(), true);
            }
        });
    }

    function showYearSelector(years, originalQuestion) {
        var html = '<div class="text-xs mb-1">Select year:</div><div class="flex flex-wrap gap-1">';
        years.forEach(function(y) {
            html += '<button class="year-btn bg-[#2d6a4f] text-white px-2 py-1 rounded text-xs" data-q="' + escapeHtml(originalQuestion) + '" data-y="' + y + '">' + y + '</button>';
        });
        html += '</div>';
        appendMessage(html, 'ai', Date.now(), true);

        chatMessages.querySelectorAll('.year-btn').forEach(function(btn) {
            btn.onclick = function() {
                sendWithYear(this.getAttribute('data-q'), parseInt(this.getAttribute('data-y')));
            };
        });
        setTimeout(scrollToBottom, 50);
    }

    window.sendWithYear = function(question, year) {
        sendMessage(question + ' ' + year);
    };

    function detectChartType(data, sql) {
        if (!data || !data.rows || data.rows.length < 1) return null;
        var keys = Object.keys(data.rows[0]);
        if (!keys || keys.length < 2) return null;

        // Check for year/annee column (time series -> line chart)
        var hasYear = keys.some(function(k) { return k.toLowerCase().includes('year') || k.toLowerCase().includes('annee'); });
        if (hasYear) return 'line';

        // Count numeric columns
        var firstRow = data.rows[0];
        var numericKeys = keys.filter(function(k) {
            var val = firstRow[k];
            return val !== null && val !== undefined && (typeof val === 'number' || (!isNaN(Number(val)) && val !== ''));
        });

        if (numericKeys.length === 0) return null;

        // Check SQL for GROUP BY (distribution queries -> pie chart)
        if (sql) {
            var sqlLower = sql.toLowerCase();
            // Use pie chart for "by X" type queries (GROUP BY)
            // Increased threshold to 25 to handle more communes
            if (sqlLower.includes('group by') && data.rows.length <= 25) {
                console.log('[Chart] Detected pie chart from GROUP BY, rows:', data.rows.length);
                return 'pie';
            }
        }

        // Single row with numeric columns -> bar chart
        if (data.rows.length === 1) return 'bar';

        // Few rows with 1-2 numeric cols -> pie, otherwise bar
        if (data.rows.length <= 8 && numericKeys.length <= 2) return 'pie';
        return 'bar';
    }

    function renderChart(canvasId, data, chartType) {
        // Check if Chart.js is loaded
        if (typeof Chart === 'undefined') {
            console.error('Chart.js not loaded!');
            var errDiv = document.getElementById(canvasId + '-error');
            if (!errDiv) {
                errDiv = document.createElement('div');
                errDiv.id = canvasId + '-error';
                errDiv.className = 'text-xs text-red-500 p-2';
                var canvas = document.getElementById(canvasId);
                if (canvas && canvas.parentNode) canvas.parentNode.appendChild(errDiv);
            }
            errDiv.textContent = 'Chart.js not loaded. Please refresh the page.';
            return;
        }

        var canvas = document.getElementById(canvasId);
        if (!canvas) {
            console.error('Canvas not found:', canvasId);
            return;
        }

        // Destroy existing chart
        if (charts[canvasId]) {
            charts[canvasId].destroy();
            delete charts[canvasId];
        }

        // Validate data
        if (!data || !data.rows || data.rows.length === 0) {
            console.error('No data for chart');
            return;
        }

        var keys = Object.keys(data.rows[0]);
        console.log('Chart data:', { canvasId, chartType, keys, rows: data.rows.length, sampleRow: data.rows[0] });

        // Find label key (first non-numeric key)
        var labelKey = keys.find(function(k) {
            var val = data.rows[0][k];
            return val !== null && val !== undefined && (typeof val === 'string' || isNaN(Number(val)));
        }) || keys[0];

        // Find value key (prefer last numeric column)
        var numericKeys = keys.filter(function(k) {
            var val = data.rows[0][k];
            return val !== null && val !== undefined && (typeof val === 'number' || (!isNaN(Number(val)) && val !== ''));
        });

        if (numericKeys.length === 0) {
            console.error('No numeric columns found for chart');
            return;
        }

        console.log('Using labelKey:', labelKey, 'numericKeys:', numericKeys);
        
        // Build labels and datasets for ALL numeric columns
        var labels = data.rows.map(function(r) { return String(r[labelKey] || 'Unknown'); });
        
        // Create a dataset for each numeric column
        // Extended color palette for pie charts (20 colors)
        var pieColors = [
            '#2d6a4f','#40916c','#52b788','#74c69d','#95d5b2','#b7e4c7','#d8f3dc','#1b4332','#588157','#3a5a40',
            '#2d6a4f','#40916c','#52b788','#74c69d','#95d5b2','#b7e4c7','#d8f3dc','#1b4332','#588157','#3a5a40'
        ];
        var barColors = ['rgba(45,106,79,0.6)','rgba(64,145,108,0.6)','rgba(82,183,136,0.6)','rgba(116,198,157,0.6)','rgba(149,213,178,0.6)'];
        var datasets = numericKeys.map(function(key, idx) {
            return {
                label: key,
                data: data.rows.map(function(r) {
                    var rawVal = r[key];
                    var val = (typeof rawVal === 'number') ? rawVal : Number(rawVal);
                    if (isNaN(val) || val === null || val === undefined) return 0;
                    return Number(val);
                }),
                backgroundColor: chartType === 'pie' ? pieColors : barColors[idx % barColors.length],
                borderColor: '#2d6a4f',
                borderWidth: 1,
                fill: chartType === 'line' ? false : true,
                tension: 0.3,
                spanGaps: true
            };
        });
        
        // For pie charts, use only the first numeric column with pie colors
        if (chartType === 'pie' && datasets.length > 0) {
            datasets = [{
                label: datasets[0].label,
                data: datasets[0].data,
                backgroundColor: pieColors,
                borderColor: '#2d6a4f',
                borderWidth: 1
            }];
        }
        
        console.log('Datasets:', datasets.length, 'Labels:', labels.length, 'Chart type:', chartType);

        // For pie charts, ensure we have enough colors
        if (chartType === 'pie' && labels.length > pieColors.length) {
            console.warn('Pie chart has more labels (' + labels.length + ') than colors (' + pieColors.length + '), colors will repeat');
        }

        // Check if any dataset has valid data
        var hasValidData = datasets.some(function(ds) {
            return ds.data.some(function(v) { return v > 0; });
        });

        if (!hasValidData) {
            console.warn('No valid numeric data for chart (all zeros)');
        }

        // Create chart
        try {
            var ctx = canvas.getContext('2d');
            console.log('[Chart] Rendering', chartType, 'chart on canvas', canvasId, 'with', labels.length, 'labels');
            charts[canvasId] = new Chart(ctx, {
                type: chartType === 'bar' ? 'bar' : (chartType === 'line' ? 'line' : 'pie'),
                data: {
                    labels: labels,
                    datasets: datasets
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { display: chartType === 'pie' || datasets.length > 1 },
                        tooltip: { enabled: true }
                    },
                    scales: chartType !== 'pie' ? {
                        y: {
                            beginAtZero: true,
                            ticks: { precision: 0 }
                        },
                        x: {
                            ticks: {
                                autoSkip: true,
                                maxRotation: 45
                            }
                        }
                    } : {}
                }
            });
            console.log('Chart rendered successfully:', canvasId);
        } catch(e) {
            console.error('Chart rendering error:', e);
        }
        setTimeout(scrollToBottom, 100);
    }

    var COLUMN_TRANSLATIONS = {
        'count': 'العدد', 'total': 'المجموع', 'nb': 'العدد',
        'wilaya': 'الولاية', 'wilayas': 'الولايات', 'commune': 'البلدية', 'communes': 'البلديات',
        'nom_fr': 'الاسم (فر)', 'nom_ar': 'الاسم (عر)',
        'annee': 'السنة', 'year': 'السنة',
        'avg': 'المتوسط', 'avg_size': 'متوسط الحجم', 'sum': 'المجموع',
        'percentage': 'النسبة المئوية', 'percent': '%',
        'total_farms': 'عدد المزارع', 'nb_exploitations': 'عدد المستغلات',
        'nb_tractors': 'عدد الجرارات', 'mechanization_index': 'مؤشر المكننة',
        'total_livestock': 'إجمالي الماشية', 'animal_type': 'نوع الحيوان',
        'education_level': 'المستوى التعليمي',
        'statut': 'الوضع القانوني', 'activite': 'النشاط',
        'rank': 'الترتيب', 'growth_rate': 'معدل النمو',
        'running_total': 'المجموع التراكمي',
        'stddev_size': 'الانحراف المعياري', 'variance_size': 'التباين',
        'min_size': 'أصغر حجم', 'max_size': 'أكبر حجم',
        'median_size': 'الوسيط', 'size_range': 'فئة الحجم',
        'total_surface': 'المساحة الإجمالية', 'surface': 'المساحة',
        'category': 'الفئة', 'culture_type': 'نوع المحصول',
        'total_sec': 'المساحة (بعل)', 'total_irrigue': 'المساحة (مسقي)',
        'nombre': 'العدد', 'nombre_total': 'المجموع',
        'total_ruches': 'عدد الخلايا',
    };

    function translateColumn(name) {
        return COLUMN_TRANSLATIONS[name.toLowerCase()] || name;
    }

    function buildTable(rows) {
        if (!rows || rows.length === 0) return '';
        var keys = Object.keys(rows[0]);
        // Skip single-value result tables (show only the answer text)
        if (keys.length === 1 && rows.length <= 3) return '';
        var html = '<div class="overflow-x-auto overflow-y-auto max-h-48 mt-2"><table class="text-xs border-collapse w-full">';
        html += '<thead><tr>';
        keys.forEach(function(k) {
            html += '<th class="border px-1 py-1 bg-green-100 text-left whitespace-nowrap">' + escapeHtml(translateColumn(k)) + '</th>';
        });
        html += '</tr></thead><tbody>';
        rows.forEach(function(row) {
            html += '<tr>';
            keys.forEach(function(k) {
                var val = (row[k] !== null && row[k] !== undefined) ? row[k] : '-';
                html += '<td class="border px-1 py-1 whitespace-nowrap">' + escapeHtml(String(val)) + '</td>';
            });
            html += '</tr>';
        });
        html += '</tbody></table></div>';
        return html;
    }

    function appendMessage(content, sender, time, save) {
        var div = document.createElement('div');
        div.className = 'flex ' + (sender === 'user' ? 'justify-end' : 'justify-start');
        div.setAttribute('data-msg', '1');
        div.setAttribute('data-time', time);
        var inner = document.createElement('div');
        inner.className = (sender === 'user' ? 'bg-[#2d6a4f] text-white' : 'bg-gray-200 text-gray-800') + ' px-3 py-2 rounded-lg max-w-[85%] text-sm overflow-hidden min-w-0';
        if (sender === 'ai') {
            inner.innerHTML = content;
        } else {
            inner.textContent = content;
        }
        div.appendChild(inner);
        chatMessages.appendChild(div);
        if (save) saveMessages();
        scrollToBottom();
    }

    window.sendQuickMsg = function(text) {
        chatInput.value = text;
        chatForm.dispatchEvent(new Event('submit'));
    };
});
