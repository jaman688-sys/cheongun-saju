(function () {
  const STORAGE_KEY = 'cheongun_saju_history_v6';

  const targetYearSelect = document.getElementById('target-year-select');
  const yearlyFortuneTitle = document.getElementById('yearly-fortune-title');
  const yearlyFortuneSubtitle = document.getElementById('yearly-fortune-subtitle');
  const jumpDeepYearLabel = document.getElementById('jump-deep-year-label');
  const deep2027Title = document.getElementById('deep-2027-title');
  const detailSectionTitle = document.getElementById('detail-section-title');
  const tabMonthlyLabel = document.getElementById('tab-monthly-label');

  const userNameInput = document.getElementById('user-name');
  const btnSolar = document.getElementById('btn-solar');
  const btnLunar = document.getElementById('btn-lunar');
  const leapMonthWrap = document.getElementById('leap-month-wrap');
  const isLeapMonthCheckbox = document.getElementById('is-leap-month');
  const btnFemale = document.getElementById('btn-female');
  const btnMale = document.getElementById('btn-male');
  const timeUnknown = document.getElementById('time-unknown');
  const birthTime = document.getElementById('birth-time');
  const birthDate = document.getElementById('birth-date');
  const birthDatePicker = document.getElementById('birth-date-picker');
  const btnDatePicker = document.getElementById('btn-date-picker');
  const form = document.getElementById('saju-form');
  const btnAnalyze = document.getElementById('btn-analyze');
  const recentHistoryBar = document.getElementById('recent-history-bar');
  const recentHistoryList = document.getElementById('recent-history-list');

  const metaSummary = document.getElementById('meta-summary');
  const sajuTableBody = document.getElementById('saju-table-body');
  const elementBalanceBadge = document.getElementById('element-balance-badge');
  const fiveElementsBars = document.getElementById('five-elements-bars');
  const personalitySubtitle = document.getElementById('personality-subtitle');
  const personalityText = document.getElementById('personality-text');
  const fortuneText = document.getElementById('fortune-text');
  const cardPillarBadge = document.getElementById('card-pillar-badge');
  const cardBirthStamp = document.getElementById('card-birth-stamp');
  const cardQuote = document.getElementById('card-quote');
  const cardKeywords = document.getElementById('card-keywords');
  const cardFooterTitle = document.getElementById('card-footer-title');
  const cardArtworkImg = document.getElementById('card-artwork-img');
  const btnArtDay = document.getElementById('btn-art-day');
  const btnArtYongsin = document.getElementById('btn-art-yongsin');
  const cardCaptureEl = document.getElementById('saju-card-capture');
  const btnSaveCard = document.getElementById('btn-save-card');
  const btnShareCard = document.getElementById('btn-share-card');
  const feedbackBox = document.getElementById('action-feedback');
  const feedbackText = document.getElementById('action-feedback-text');

  // 오늘의 운세 (일진) 요소
  const btnLoadDaily = document.getElementById('btn-load-daily');
  const dailyIljinBadge = document.getElementById('daily-iljin-badge');
  const dailyEmpty = document.getElementById('daily-empty');
  const dailyLoading = document.getElementById('daily-loading');
  const dailyContent = document.getElementById('daily-content');

  // 두 사람 궁합 보기 요소
  const compatForm = document.getElementById('compat-form');
  const compatMePill = document.getElementById('compat-me-pill');
  const compatRelBtns = document.querySelectorAll('.compat-rel-btn');
  const partnerNameInput = document.getElementById('partner-name');
  const partnerBirthDate = document.getElementById('partner-birth-date');
  const partnerBtnSolar = document.getElementById('partner-btn-solar');
  const partnerBtnLunar = document.getElementById('partner-btn-lunar');
  const partnerTimeUnknown = document.getElementById('partner-time-unknown');
  const partnerBirthTime = document.getElementById('partner-birth-time');
  const partnerBtnMale = document.getElementById('partner-btn-male');
  const partnerBtnFemale = document.getElementById('partner-btn-female');
  const btnCompatAnalyze = document.getElementById('btn-compat-analyze');
  const compatLoading = document.getElementById('compat-loading');
  const compatResult = document.getElementById('compat-result');

  // 이름 · 성명학 사주 풀이 섹션 요소
  const nameSajuSection = document.getElementById('name-saju-section');
  const nameSajuBadge = document.getElementById('name-saju-badge');
  const nameSajuLoading = document.getElementById('name-saju-loading');
  const nameSajuContent = document.getElementById('name-saju-content');

  // 2027년 심층 해설 전용 섹션 요소
  const btnJumpDeep2027 = document.getElementById('btn-jump-deep-2027');
  const deep2027Section = document.getElementById('deep-2027-section');
  const deep2027PillarBadge = document.getElementById('deep-2027-pillar-badge');
  const deep2027Empty = document.getElementById('deep-2027-empty');
  const deep2027Loading = document.getElementById('deep-2027-loading');
  const deep2027Content = document.getElementById('deep-2027-content');

  // 상세 운세 섹션 요소
  const btnLoadDetail = document.getElementById('btn-load-detail');
  const detailSourceBadge = document.getElementById('detail-source-badge');
  const detailTabBtns = document.querySelectorAll('.detail-tab-btn');
  const detailLoading = document.getElementById('detail-loading');
  const detailEmpty = document.getElementById('detail-empty');
  const detailPanels = {
    core: document.getElementById('detail-panel-core'),
    areas: document.getElementById('detail-panel-areas'),
    career: document.getElementById('detail-panel-career'),
    exam: document.getElementById('detail-panel-exam'),
    monthly: document.getElementById('detail-panel-monthly'),
    lucky: document.getElementById('detail-panel-lucky'),
    fashion: document.getElementById('detail-panel-fashion'),
  };

  // AI 1:1 심층 상담 Q&A 요소
  const qaForm = document.getElementById('qa-form');
  const qaInput = document.getElementById('qa-input');
  const qaSubmit = document.getElementById('qa-submit');
  const qaMessages = document.getElementById('qa-messages');
  const btnClearQa = document.getElementById('btn-clear-qa');
  const qaPresetBtns = document.querySelectorAll('.qa-preset-btn');

  let calendarType = '양력';
  let genderType = '여성';
  let isSubmitting = false;
  let isLoadingDetail = false;
  let isLoadingDaily = false;
  let isLoadingCompat = false;
  let isAskingQa = false;
  let compatRelation = '연인 · 썸';
  let partnerCalendarType = '양력';
  let partnerGenderType = '남성';
  let activeDetailTab = 'core';
  let lastDetailKey = '';
  let hasDetailData = false;
  let currentSajuData = null;
  let qaHistory = [];
  let cardArtworkMode = 'day'; // 'day' | 'yongsin'

  const ARTWORK_LABELS = {
    wood:  '목(木) 생기의 숲과 달 아트워크',
    fire:  '화(火) 따뜻한 등불과 밤산 아트워크',
    earth: '토(土) 금빛 대지와 산맥 아트워크',
    metal: '금(金) 은빛 보름달과 별자리 아트워크',
    water: '수(水) 고요한 밤바다와 달빛 아트워크',
  };

  function updateCardArtwork(saju) {
    if (!cardArtworkImg || !saju) return;
    const dayEl = (saju.pillars && saju.pillars.day && saju.pillars.day.stem && saju.pillars.day.stem.element) || 'water';
    const yongEl = (saju.yongsin && saju.yongsin.yongsin && saju.yongsin.yongsin.key) || dayEl;
    const targetEl = cardArtworkMode === 'yongsin' ? yongEl : dayEl;
    const url = '/assets/card_' + targetEl + '.jpg';
    cardArtworkImg.src = url;
    cardArtworkImg.alt = ARTWORK_LABELS[targetEl] || '맞춤 동양풍 사주 카드 아트워크';
  }

  if (btnArtDay && btnArtYongsin) {
    btnArtDay.addEventListener('click', function () {
      cardArtworkMode = 'day';
      setTogglePair(btnArtDay, btnArtYongsin);
      updateCardArtwork(currentSajuData);
    });
    btnArtYongsin.addEventListener('click', function () {
      cardArtworkMode = 'yongsin';
      setTogglePair(btnArtYongsin, btnArtDay);
      updateCardArtwork(currentSajuData);
    });
  }

  const ELEMENT_STYLE = {
    wood:  { text: 'text-wood',  bg: 'bg-wood-container',  onBg: 'text-on-wood-container',  bar: 'bg-wood',  label: '목(木)' },
    fire:  { text: 'text-fire',  bg: 'bg-fire-container',  onBg: 'text-on-fire-container',  bar: 'bg-fire',  label: '화(火)' },
    earth: { text: 'text-earth', bg: 'bg-earth-container', onBg: 'text-on-earth-container', bar: 'bg-earth', label: '토(土)' },
    metal: { text: 'text-metal', bg: 'bg-metal-container', onBg: 'text-on-metal-container', bar: 'bg-metal', label: '금(金)' },
    water: { text: 'text-water', bg: 'bg-water-container', onBg: 'text-on-water-container', bar: 'bg-water', label: '수(水)' },
    none:  { text: 'text-outline', bg: 'bg-surface-container-highest', onBg: 'text-on-surface-variant', bar: 'bg-outline', label: '-' },
  };

  const ELEMENT_KEYS = ['wood', 'fire', 'earth', 'metal', 'water'];
  const STEMS_KO = ['갑', '을', '병', '정', '무', '기', '경', '신', '임', '계'];
  const STEMS_HJ = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸'];
  const BRANCHES_KO = ['자', '축', '인', '묘', '진', '사', '오', '미', '신', '유', '술', '해'];
  const BRANCHES_HJ = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥'];

  function getSelectedYearMeta() {
    const y = parseInt((targetYearSelect && targetYearSelect.value) || '2027', 10) || 2027;
    const sIdx = ((y - 4) % 10 + 10) % 10;
    const bIdx = ((y - 4) % 12 + 12) % 12;
    const ganjiKo = STEMS_KO[sIdx] + BRANCHES_KO[bIdx];
    const ganjiHj = STEMS_HJ[sIdx] + BRANCHES_HJ[bIdx];
    const yearLabel = ganjiKo + '년(' + ganjiHj + '年)';
    return { year: y, ganjiKo: ganjiKo, yearLabel: yearLabel, fullLabel: y + '년 ' + yearLabel };
  }

  function syncYearUI() {
    const ym = getSelectedYearMeta();
    if (yearlyFortuneTitle) yearlyFortuneTitle.textContent = ym.year + '년 올해의 운세';
    if (yearlyFortuneSubtitle) yearlyFortuneSubtitle.textContent = ym.yearLabel + ' 총운';
    if (jumpDeepYearLabel) jumpDeepYearLabel.textContent = ym.year + '년 심층 해설 자세히 읽기';
    if (deep2027Title) deep2027Title.textContent = ym.fullLabel + ' 나만의 사주 심층 해설';
    if (detailSectionTitle) detailSectionTitle.textContent = ym.fullLabel + ' 심층 사주 · 영역별 풀이';
    if (tabMonthlyLabel) tabMonthlyLabel.textContent = ym.year + ' 월별 사주';
  }

  if (targetYearSelect) {
    targetYearSelect.addEventListener('change', function () {
      syncYearUI();
      const norm = normalizeBirthDate(birthDate.value);
      if (norm && currentSajuData) {
        requestSajuAnalysis(true, false);
      }
    });
  }

  function escapeHtml(str) {
    return String(str == null ? '' : str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  function setTogglePair(activeBtn, inactiveBtn) {
    activeBtn.setAttribute('aria-pressed', 'true');
    activeBtn.classList.remove('text-on-surface-variant', 'hover:text-on-surface');
    activeBtn.classList.add('bg-primary', 'text-on-primary');

    inactiveBtn.setAttribute('aria-pressed', 'false');
    inactiveBtn.classList.remove('bg-primary', 'text-on-primary');
    inactiveBtn.classList.add('text-on-surface-variant', 'hover:text-on-surface');
  }

  function syncLeapMonthVisibility() {
    if (!leapMonthWrap) return;
    const isLunar = calendarType === '음력';
    leapMonthWrap.hidden = !isLunar;
    if (!isLunar && isLeapMonthCheckbox) {
      isLeapMonthCheckbox.checked = false;
    }
  }

  btnSolar.addEventListener('click', function () {
    calendarType = '양력';
    setTogglePair(btnSolar, btnLunar);
    syncLeapMonthVisibility();
  });

  btnLunar.addEventListener('click', function () {
    calendarType = '음력';
    setTogglePair(btnLunar, btnSolar);
    syncLeapMonthVisibility();
  });

  btnFemale.addEventListener('click', function () {
    genderType = '여성';
    setTogglePair(btnFemale, btnMale);
  });

  btnMale.addEventListener('click', function () {
    genderType = '남성';
    setTogglePair(btnMale, btnFemale);
  });

  timeUnknown.addEventListener('change', function () {
    birthTime.disabled = timeUnknown.checked;
    birthTime.classList.toggle('opacity-50', timeUnknown.checked);
  });

  // 생년월일 클릭 후 숫자 8자리 바로 입력 + 자동 YYYY-MM-DD 포맷 + 달력 피커 연동
  function normalizeBirthDate(raw) {
    const digits = String(raw || '').replace(/\D/g, '').slice(0, 8);
    if (digits.length === 8) {
      return digits.slice(0, 4) + '-' + digits.slice(4, 6) + '-' + digits.slice(6, 8);
    }
    return '';
  }

  function formatBirthDateTyping(raw) {
    const digits = String(raw || '').replace(/\D/g, '').slice(0, 8);
    if (digits.length <= 4) return digits;
    if (digits.length <= 6) return digits.slice(0, 4) + '-' + digits.slice(4);
    return digits.slice(0, 4) + '-' + digits.slice(4, 6) + '-' + digits.slice(6);
  }

  if (birthDate) {
    birthDate.addEventListener('focus', function () {
      if (birthDate.value) {
        birthDate.select();
      }
    });
    birthDate.addEventListener('input', function () {
      const formatted = formatBirthDateTyping(birthDate.value);
      if (birthDate.value !== formatted) {
        birthDate.value = formatted;
      }
      if (birthDatePicker && formatted.length === 10) {
        birthDatePicker.value = formatted;
      }
    });
  }

  if (btnDatePicker && birthDatePicker) {
    btnDatePicker.addEventListener('click', function () {
      const norm = normalizeBirthDate(birthDate.value);
      if (norm) birthDatePicker.value = norm;
      if (typeof birthDatePicker.showPicker === 'function') {
        birthDatePicker.showPicker();
      } else {
        birthDatePicker.focus();
        birthDatePicker.click();
      }
    });
    birthDatePicker.addEventListener('change', function () {
      if (birthDatePicker.value) {
        birthDate.value = birthDatePicker.value;
      }
    });
  }

  function showFeedback(message, durationMs) {
    feedbackText.textContent = message;
    feedbackBox.hidden = false;
    window.clearTimeout(feedbackBox._timer);
    feedbackBox._timer = window.setTimeout(function () {
      feedbackBox.hidden = true;
    }, durationMs || 4500);
  }

  function getCurrentInputPayload() {
    const normalized = normalizeBirthDate(birthDate.value);
    const ym = getSelectedYearMeta();
    return {
      user_name: (userNameInput ? userNameInput.value : '').trim(),
      target_year: ym.year,
      birth_date: normalized,
      calendar_type: calendarType,
      is_leap_month: Boolean(calendarType === '음력' && isLeapMonthCheckbox && isLeapMonthCheckbox.checked),
      birth_time: birthTime.value,
      time_unknown: timeUnknown.checked,
      gender: genderType,
    };
  }

  function getInputKey(req) {
    return [
      req.user_name || '',
      String(req.target_year || 2027),
      req.birth_date,
      req.calendar_type,
      req.is_leap_month ? 'leap' : 'std',
      req.time_unknown ? 'unknown' : req.birth_time,
      req.gender,
    ].join('|');
  }

  // --- 최근 조회 기록 & 캐시 (localStorage) ---
  function loadHistoryStore() {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      const parsed = raw ? JSON.parse(raw) : [];
      return Array.isArray(parsed) ? parsed : [];
    } catch (e) {
      return [];
    }
  }

  function saveHistoryStore(list) {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(list.slice(0, 5)));
    } catch (e) {
      // ignore quota errors
    }
  }

  function upsertHistoryEntry(req, patch) {
    const key = getInputKey(req);
    const list = loadHistoryStore();
    const existingIdx = list.findIndex(function (item) { return item.key === key; });
    const base = existingIdx >= 0 ? list[existingIdx] : { key: key, req: req, label: '' };
    const updated = Object.assign({}, base, patch, { key: key, req: req, updatedAt: Date.now() });
    if (patch.basic && patch.basic.saju) {
      updated.label = patch.basic.saju.input.meta_summary;
    } else if (!updated.label) {
      updated.label = req.calendar_type + ' ' + req.birth_date.replace(/-/g, '.') + ' · ' + req.gender;
    }
    if (existingIdx >= 0) list.splice(existingIdx, 1);
    list.unshift(updated);
    saveHistoryStore(list);
    renderRecentHistory();
  }

  function findCachedEntry(req) {
    const key = getInputKey(req);
    return loadHistoryStore().find(function (item) { return item.key === key; }) || null;
  }

  function applyInputFromRequest(req) {
    if (userNameInput) {
      userNameInput.value = req.user_name || '';
    }
    if (targetYearSelect && req.target_year) {
      targetYearSelect.value = String(req.target_year);
      syncYearUI();
    }
    birthDate.value = req.birth_date || '1995-08-15';
    calendarType = req.calendar_type === '음력' ? '음력' : '양력';
    if (calendarType === '음력') {
      setTogglePair(btnLunar, btnSolar);
    } else {
      setTogglePair(btnSolar, btnLunar);
    }
    syncLeapMonthVisibility();
    if (isLeapMonthCheckbox) {
      isLeapMonthCheckbox.checked = Boolean(req.is_leap_month);
    }
    timeUnknown.checked = Boolean(req.time_unknown);
    birthTime.disabled = timeUnknown.checked;
    birthTime.classList.toggle('opacity-50', timeUnknown.checked);
    if (req.birth_time && !req.time_unknown) {
      birthTime.value = req.birth_time;
    }
    genderType = req.gender === '남성' ? '남성' : '여성';
    if (genderType === '남성') {
      setTogglePair(btnMale, btnFemale);
    } else {
      setTogglePair(btnFemale, btnMale);
    }
  }

  function renderRecentHistory() {
    if (!recentHistoryBar || !recentHistoryList) return;
    const list = loadHistoryStore();
    if (list.length === 0) {
      recentHistoryBar.hidden = true;
      return;
    }
    recentHistoryBar.hidden = false;
    recentHistoryList.innerHTML = list.map(function (item, idx) {
      return (
        '<button type="button" data-history-idx="' + idx + '" class="recent-history-chip px-2.5 py-1 rounded-full bg-surface-container border border-outline-variant hover:border-primary text-on-surface-variant hover:text-primary font-label text-label-sm transition-colors">' +
          escapeHtml(item.label) +
        '</button>'
      );
    }).join('');

    recentHistoryList.querySelectorAll('.recent-history-chip').forEach(function (chip) {
      chip.addEventListener('click', function () {
        const idx = parseInt(chip.getAttribute('data-history-idx'), 10);
        const entry = loadHistoryStore()[idx];
        if (!entry) return;
        applyInputFromRequest(entry.req);
        if (entry.basic) {
          renderResult(entry.basic);
          showFeedback('저장된 최근 사주 풀이를 즉시 불러왔습니다.', 3000);
        }
        if (entry.detail) {
          renderDetailAll(entry.detail, getInputKey(entry.req));
        } else {
          requestDetailAnalysis(false);
        }
      });
    });
  }

  // --- 기본 사주 렌더링 ---
  function setLoadingState(loading) {
    isSubmitting = loading;
    btnAnalyze.disabled = loading;
    btnAnalyze.classList.toggle('opacity-70', loading);
    btnAnalyze.classList.toggle('cursor-wait', loading);
    if (loading) {
      btnAnalyze.innerHTML =
        '<span class="material-symbols-outlined text-title-md animate-spin-slow" aria-hidden="true">progress_activity</span>' +
        '<span data-design-text-token="label-lg" class="font-label text-label-lg">AI 사주 풀이 중...</span>';
    } else {
      btnAnalyze.innerHTML =
        '<span class="material-symbols-outlined text-title-md" aria-hidden="true">auto_awesome</span>' +
        '<span data-design-text-token="label-lg" class="font-label text-label-lg">내 사주 보기</span>';
    }
  }

  function renderCell(item, isDayPillar) {
    const style = ELEMENT_STYLE[item.element] || ELEMENT_STYLE.none;
    const boxClass = isDayPillar
      ? 'rounded bg-surface-container-highest border border-primary py-gutter-sm px-gutter-xs flex flex-col items-center gap-1'
      : 'rounded bg-surface-container-high border border-outline-variant py-gutter-sm px-gutter-xs flex flex-col items-center gap-1';

    return (
      '<td class="p-gutter-xs">' +
        '<div class="' + boxClass + '">' +
          '<span data-design-text-token="headline-md" class="font-headline text-headline-md ' + style.text + '">' + escapeHtml(item.display) + '</span>' +
          '<span data-design-text-token="label-sm" class="font-label text-label-sm px-2 py-0.5 rounded-full ' + style.bg + ' ' + style.onBg + '">' + escapeHtml(item.badge) + '</span>' +
        '</div>' +
      '</td>'
    );
  }

  function renderSajuTable(pillars) {
    const order = [
      { key: 'hour', isDay: false },
      { key: 'day', isDay: true },
      { key: 'month', isDay: false },
      { key: 'year', isDay: false },
    ];

    const stemRow =
      '<tr>' +
        '<th scope="row" class="py-gutter-sm font-label text-label-md text-on-surface-variant text-left pr-gutter-sm">' +
          '<span data-design-text-token="label-md">천간</span>' +
        '</th>' +
        order.map(function (col) { return renderCell(pillars[col.key].stem, col.isDay); }).join('') +
      '</tr>';

    const branchRow =
      '<tr>' +
        '<th scope="row" class="py-gutter-sm font-label text-label-md text-on-surface-variant text-left pr-gutter-sm">' +
          '<span data-design-text-token="label-md">지지</span>' +
        '</th>' +
        order.map(function (col) { return renderCell(pillars[col.key].branch, col.isDay); }).join('') +
      '</tr>';

    sajuTableBody.innerHTML = stemRow + branchRow;
  }

  function renderFiveElements(elements) {
    elementBalanceBadge.textContent = elements.balance_badge;
    fiveElementsBars.innerHTML = ELEMENT_KEYS.map(function (key) {
      const style = ELEMENT_STYLE[key];
      const pct = elements.percentages[key] || 0;
      return (
        '<div class="grid grid-cols-12 items-center gap-gutter-sm">' +
          '<div class="col-span-3 sm:col-span-2 flex items-center gap-gutter-xs">' +
            '<span class="w-2.5 h-2.5 rounded-full ' + style.bar + ' shrink-0"></span>' +
            '<span data-design-text-token="label-lg" class="font-label text-label-lg text-on-surface">' + style.label + '</span>' +
          '</div>' +
          '<div class="col-span-7 sm:col-span-8 h-3 rounded-full bg-surface-container-highest overflow-hidden">' +
            '<div class="h-full rounded-full ' + style.bar + ' transition-all duration-500" style="width: ' + pct + '%;"></div>' +
          '</div>' +
          '<div class="col-span-2 text-right">' +
            '<span data-design-text-token="mono-md" class="font-mono text-mono-md text-on-surface-variant tabular-nums">' + pct + '%</span>' +
          '</div>' +
        '</div>'
      );
    }).join('');
  }

  function renderKeywords(keywords) {
    cardKeywords.innerHTML = (keywords || []).map(function (kw, idx) {
      const colorClass = (idx === 0 || idx === 3) ? 'text-primary' : 'text-on-surface';
      return (
        '<span data-design-text-token="label-md" class="font-label text-label-md px-gutter-sm py-1 rounded-full bg-surface-container-high border border-outline-variant ' + colorClass + '">' +
          escapeHtml(kw) +
        '</span>'
      );
    }).join('');
  }

  function renderResult(data) {
    const saju = data.saju;
    const ai = data.ai;
    currentSajuData = saju;

    metaSummary.textContent = saju.input.meta_summary;
    renderSajuTable(saju.pillars);
    renderFiveElements(saju.elements);

    personalitySubtitle.textContent = saju.day_pillar_display + ' 일주 기질';
    personalityText.textContent = ai.personality_summary;
    fortuneText.textContent = ai.yearly_fortune;

    cardPillarBadge.textContent = saju.day_pillar_display + ' 일주 · ' + ai.pillar_epithet;
    cardBirthStamp.textContent = saju.input.display_date_dot;
    cardQuote.textContent = '“' + ai.card_quote + '”';
    renderKeywords(ai.keywords);
    updateCardArtwork(saju);

    if (cardFooterTitle) {
      const uname = saju.input && saju.input.user_name;
      cardFooterTitle.textContent = uname
        ? uname + '님 · 청운(靑雲) AI 사주 명식 카드'
        : '청운(靑雲) AI 사주 명식 카드';
    }
    // 이름 입력 시 기본 발음오행 영역을 먼저 보여주고 상세 로딩 대기
    renderNameSajuSection(null, saju);
    if (compatMePill && saju.input) {
      compatMePill.textContent = '나: ' + saju.input.meta_summary;
    }
  }

  async function requestSajuAnalysis(showSuccessToast, forceRefresh) {
    if (isSubmitting) return;
    const req = getCurrentInputPayload();
    if (!req.birth_date) {
      showFeedback('생년월일 8자리를 입력해 주세요. (예: 19950815)');
      if (birthDate) birthDate.focus();
      return;
    }

    const cached = !forceRefresh ? findCachedEntry(req) : null;
    if (cached && cached.basic) {
      renderResult(cached.basic);
      if (cached.detail) {
        renderDetailAll(cached.detail, getInputKey(req));
      } else {
        requestDetailAnalysis(false);
      }
      if (showSuccessToast) {
        showFeedback('저장된 사주 풀이를 불러왔습니다. (새로 분석하려면 상세 버튼으로 갱신 가능)');
      }
      return;
    }

    setLoadingState(true);
    try {
      const res = await fetch('/api/saju', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(req),
      });

      const payload = await res.json();
      if (!res.ok) {
        throw new Error(payload.detail || '사주 풀이 요청 중 오류가 발생했습니다.');
      }

      renderResult(payload);
      upsertHistoryEntry(req, { basic: payload });

      if (payload.ai_notice) {
        showFeedback(payload.ai_notice, 6500);
      } else if (showSuccessToast) {
        showFeedback('만세력 계산과 Gemini AI 사주 풀이가 완료되었습니다.');
      }

      // 이어서 2027년 심층 사주 + 오늘의 일진 운세 자동 생성
      requestDetailAnalysis(true);
      requestDailyFortune();
    } catch (err) {
      showFeedback(err.message || '서버 연결에 실패했습니다. 잠시 후 다시 시도해 주세요.', 5000);
    } finally {
      setLoadingState(false);
    }
  }

  // --- 상세 운세 5개 탭 렌더링 ---
  function switchDetailTab(tabName) {
    activeDetailTab = tabName;
    detailTabBtns.forEach(function (btn) {
      const isSelected = btn.getAttribute('data-detail-tab') === tabName;
      btn.setAttribute('aria-selected', isSelected ? 'true' : 'false');
      if (isSelected) {
        btn.classList.remove('text-on-surface-variant', 'hover:text-on-surface');
        btn.classList.add('bg-primary', 'text-on-primary');
      } else {
        btn.classList.remove('bg-primary', 'text-on-primary');
        btn.classList.add('text-on-surface-variant', 'hover:text-on-surface');
      }
    });

    Object.keys(detailPanels).forEach(function (key) {
      if (!detailPanels[key]) return;
      detailPanels[key].hidden = !(hasDetailData && !isLoadingDetail && key === tabName);
    });
  }

  function clampScore(val) {
    const n = parseInt(val, 10);
    if (Number.isNaN(n)) return 80;
    return Math.max(0, Math.min(100, n));
  }

  function sanitizeHex(hex) {
    const str = String(hex || '').trim();
    return /^#[0-9A-Fa-f]{6}$/.test(str) ? str : '#E6C383';
  }

  function renderCorePanel(saju, daeunInsight) {
    if (!detailPanels.core || !saju) return;
    const ys = saju.yongsin || {};
    const de = saju.daeun || { cycles: [], current_cycle: {} };
    const shinsal = Array.isArray(saju.shinsal) ? saju.shinsal : [];

    const yongStyle = ELEMENT_STYLE[(ys.yongsin && ys.yongsin.key) || 'earth'] || ELEMENT_STYLE.earth;
    const heeStyle = ELEMENT_STYLE[(ys.heesin && ys.heesin.key) || 'fire'] || ELEMENT_STYLE.fire;
    const giStyle = ELEMENT_STYLE[(ys.gisin && ys.gisin.key) || 'wood'] || ELEMENT_STYLE.wood;

    const daeunCardsHtml = (de.cycles || []).map(function (c) {
      const sStyle = ELEMENT_STYLE[c.stem_element] || ELEMENT_STYLE.none;
      const boxCls = c.is_current
        ? 'rounded-lg bg-surface-container-highest border-2 border-primary p-gutter-sm flex flex-col items-center gap-1 text-center'
        : 'rounded-lg bg-surface-container border border-outline-variant p-gutter-sm flex flex-col items-center gap-1 text-center';
      const curTag = c.is_current
        ? '<span class="font-label text-[11px] px-2 py-0.5 rounded-full bg-primary text-on-primary">' + escapeHtml(de.target_year || getSelectedYearMeta().year) + ' 현재</span>'
        : '<span class="font-mono text-[11px] text-on-surface-variant">' + escapeHtml(c.age_range) + '</span>';

      return (
        '<div class="' + boxCls + '">' +
          curTag +
          '<span class="font-headline text-title-md ' + sStyle.text + '">' + escapeHtml(c.ganji_display) + '</span>' +
          '<span class="font-label text-label-sm text-on-surface-variant">' + escapeHtml(c.stem_tengod + ' · ' + c.branch_tengod) + '</span>' +
          (c.is_current ? '<span class="font-mono text-[11px] text-primary">' + escapeHtml(c.age_range) + '</span>' : '') +
        '</div>'
      );
    }).join('');

    const shinsalHtml = shinsal.map(function (s) {
      return (
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-gutter-xs">' +
          '<div class="flex items-center justify-between gap-gutter-xs">' +
            '<h4 class="font-headline text-title-md text-primary">' + escapeHtml(s.name) + ' <span class="text-label-md text-on-surface-variant">(' + escapeHtml(s.hanja) + ')</span></h4>' +
            '<span class="font-label text-label-sm px-2 py-0.5 rounded-full bg-surface-container-high border border-primary-container text-primary">' + escapeHtml(s.category) + '</span>' +
          '</div>' +
          '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(s.description) + '</p>' +
        '</article>'
      );
    }).join('');

    detailPanels.core.innerHTML =
      // 1) 용신 · 희신 · 기신
      '<article class="rounded-lg bg-surface-container border border-primary-container p-gutter-lg flex flex-col gap-gutter-md">' +
        '<header class="flex flex-wrap items-center justify-between gap-gutter-sm">' +
          '<div class="flex items-center gap-gutter-sm">' +
            '<span class="material-symbols-outlined text-primary text-title-lg" aria-hidden="true">balance</span>' +
            '<h3 class="font-headline text-title-lg text-primary">용신(用神) · 희신 · 기신 분석</h3>' +
          '</div>' +
          '<span class="font-label text-label-md px-3 py-1 rounded-full bg-surface-container-high border border-outline-variant text-on-surface">일간 강약: ' + escapeHtml(ys.strength || '') + '</span>' +
        '</header>' +
        '<div class="grid grid-cols-1 sm:grid-cols-3 gap-gutter-sm">' +
          '<div class="rounded bg-surface-container-lowest border border-outline-variant p-gutter-md flex flex-col gap-1">' +
            '<span class="font-label text-label-sm text-on-surface-variant">용신 (가장 필요한 기운)</span>' +
            '<span class="font-headline text-headline-md ' + yongStyle.text + '">' + escapeHtml((ys.yongsin && ys.yongsin.label) || '') + '</span>' +
          '</div>' +
          '<div class="rounded bg-surface-container-lowest border border-outline-variant p-gutter-md flex flex-col gap-1">' +
            '<span class="font-label text-label-sm text-on-surface-variant">희신 (용신을 돕는 기운)</span>' +
            '<span class="font-headline text-headline-md ' + heeStyle.text + '">' + escapeHtml((ys.heesin && ys.heesin.label) || '') + '</span>' +
          '</div>' +
          '<div class="rounded bg-surface-container-lowest border border-outline-variant p-gutter-md flex flex-col gap-1">' +
            '<span class="font-label text-label-sm text-on-surface-variant">기신 (과다해 주의할 기운)</span>' +
            '<span class="font-headline text-headline-md ' + giStyle.text + '">' + escapeHtml((ys.gisin && ys.gisin.label) || '') + '</span>' +
          '</div>' +
        '</div>' +
        '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(ys.reason || '') + '</p>' +
      '</article>' +
      // 2) 10년 대운 타임라인
      '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-md">' +
        '<header class="flex flex-wrap items-center justify-between gap-gutter-sm">' +
          '<div class="flex items-center gap-gutter-sm">' +
            '<span class="material-symbols-outlined text-primary text-title-lg" aria-hidden="true">timeline</span>' +
            '<h3 class="font-headline text-title-lg text-on-surface">10년 대운(大運) 흐름</h3>' +
          '</div>' +
          '<span class="font-mono text-label-md text-primary">' + escapeHtml((de.direction || '') + ' · 대운수 ' + (de.start_age || '') + '세 · ' + (de.target_year || getSelectedYearMeta().year) + '년 ' + (de.current_korean_age || '') + '세') + '</span>' +
        '</header>' +
        '<div class="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-gutter-xs">' + daeunCardsHtml + '</div>' +
        '<div class="rounded bg-surface-container-lowest border border-outline-variant p-gutter-md">' +
          '<div class="font-label text-label-sm text-primary mb-1">현재 대운 × ' + escapeHtml(getSelectedYearMeta().fullLabel) + ' 심층 해설</div>' +
          '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(daeunInsight || '') + '</p>' +
        '</div>' +
      '</article>' +
      // 3) 주요 신살
      '<div class="flex flex-col gap-gutter-sm">' +
        '<div class="flex items-center gap-gutter-sm">' +
          '<span class="material-symbols-outlined text-primary text-title-lg" aria-hidden="true">stars</span>' +
          '<h3 class="font-headline text-title-lg text-on-surface">내 사주의 주요 신살(神殺) · 귀인</h3>' +
        '</div>' +
        '<div class="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">' + shinsalHtml + '</div>' +
      '</div>';
  }

  function renderAreasPanel(areas) {
    const ty = getSelectedYearMeta().year;
    const configs = [
      { key: 'wealth', title: ty + '년 재물운', icon: 'payments', barClass: 'bg-earth' },
      { key: 'love',   title: ty + '년 애정 · 대인운', icon: 'favorite', barClass: 'bg-fire' },
      { key: 'career', title: ty + '년 직장 · 사업운', icon: 'work', barClass: 'bg-wood' },
      { key: 'health', title: ty + '년 건강 · 컨디션운', icon: 'health_and_safety', barClass: 'bg-water' },
    ];

    detailPanels.areas.innerHTML = configs.map(function (cfg) {
      const item = (areas && areas[cfg.key]) || { score: 80, label: '안정 흐름', summary: '' };
      const score = clampScore(item.score);
      const extraRows =
        (item.opportunity || item.caution || item.action_tip)
          ? '<div class="pt-gutter-sm border-t border-outline-variant flex flex-col gap-2 text-body-md">' +
              (item.opportunity ? '<div class="flex items-start gap-2"><span class="font-label text-label-sm px-2 py-0.5 rounded bg-wood-container text-on-wood-container shrink-0 mt-0.5">기회</span><span class="font-body text-on-surface-variant">' + escapeHtml(item.opportunity) + '</span></div>' : '') +
              (item.caution ? '<div class="flex items-start gap-2"><span class="font-label text-label-sm px-2 py-0.5 rounded bg-fire-container text-on-fire-container shrink-0 mt-0.5">주의</span><span class="font-body text-on-surface-variant">' + escapeHtml(item.caution) + '</span></div>' : '') +
              (item.action_tip ? '<div class="flex items-start gap-2"><span class="font-label text-label-sm px-2 py-0.5 rounded bg-surface-container-high text-primary border border-primary-container shrink-0 mt-0.5">실천</span><span class="font-body text-on-surface">' + escapeHtml(item.action_tip) + '</span></div>' : '') +
            '</div>'
          : '';

      return (
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-md">' +
          '<header class="flex items-center justify-between gap-gutter-sm">' +
            '<div class="flex items-center gap-gutter-sm">' +
              '<span class="material-symbols-outlined text-primary text-title-lg" aria-hidden="true">' + cfg.icon + '</span>' +
              '<h3 class="font-headline text-title-lg text-on-surface">' + cfg.title + '</h3>' +
            '</div>' +
            '<span class="font-label text-label-sm px-2.5 py-1 rounded-full bg-surface-container-high border border-primary-container text-primary">' +
              escapeHtml(item.label || '운세 양호') +
            '</span>' +
          '</header>' +
          '<div class="flex items-center gap-gutter-sm">' +
            '<div class="flex-1 h-2.5 rounded-full bg-surface-container-highest overflow-hidden">' +
              '<div class="h-full rounded-full ' + cfg.barClass + ' transition-all duration-500" style="width: ' + score + '%;"></div>' +
            '</div>' +
            '<span class="font-mono text-mono-md text-primary tabular-nums">' + score + '점</span>' +
          '</div>' +
          '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(item.summary || '') + '</p>' +
          extraRows +
        '</article>'
      );
    }).join('');
  }

  function renderExamPanel(exam, saju) {
    const e = exam || {};
    const score = clampScore(e.score);
    const hasMunchang = saju && Array.isArray(saju.shinsal) && saju.shinsal.some(function (s) { return s.name === '문창귀인'; });
    const munchangBadge = hasMunchang
      ? '<span class="font-label text-label-sm px-2.5 py-1 rounded-full bg-wood-container text-on-wood-container">문창귀인 보유 · 학업/시험 강점</span>'
      : '';

    detailPanels.exam.innerHTML =
      '<article class="rounded-lg bg-surface-container border border-primary-container p-gutter-lg flex flex-col gap-gutter-md">' +
        '<div class="flex flex-col md:flex-row md:items-center justify-between gap-gutter-md">' +
          '<div class="flex items-center gap-gutter-sm">' +
            '<div class="w-11 h-11 rounded-full bg-surface-container-high border border-primary flex items-center justify-center text-primary shrink-0">' +
              '<span class="material-symbols-outlined text-headline-md" aria-hidden="true">workspace_premium</span>' +
            '</div>' +
            '<div>' +
              '<h3 class="font-headline text-title-lg text-primary">' + escapeHtml(getSelectedYearMeta().fullLabel) + ' 시험 · 합격운 총평</h3>' +
              '<p class="font-label text-label-md text-on-surface-variant">자격증 · 취업 · 공채 · 입시 · 승진 시험 기준</p>' +
            '</div>' +
          '</div>' +
          '<div class="flex flex-wrap items-center gap-gutter-sm">' +
            munchangBadge +
            '<span class="font-label text-label-md px-3 py-1 rounded-full bg-surface-container-high border border-primary text-primary">' +
              escapeHtml(e.grade || '합격 기운 상승') +
            '</span>' +
            '<span class="font-mono text-title-md text-primary tabular-nums px-3 py-1 rounded-full bg-surface-container-lowest border border-outline-variant">' +
              '합격 지수 ' + score + '점' +
            '</span>' +
          '</div>' +
        '</div>' +
        '<div class="h-2.5 rounded-full bg-surface-container-highest overflow-hidden">' +
          '<div class="h-full rounded-full bg-primary transition-all duration-500" style="width: ' + score + '%;"></div>' +
        '</div>' +
        '<p class="font-body text-body-lg text-on-surface text-pretty">' + escapeHtml(e.summary || '') + '</p>' +
        '<div class="inline-flex items-center gap-gutter-xs self-start px-3 py-1.5 rounded bg-surface-container-lowest border border-outline-variant">' +
          '<span class="material-symbols-outlined text-title-md text-primary" aria-hidden="true">event_available</span>' +
          '<span class="font-label text-label-md text-on-surface-variant">시험에 가장 유리한 시기:</span>' +
          '<span class="font-label text-label-md text-primary">' + escapeHtml(e.best_months || '상·하반기 균형') + '</span>' +
        '</div>' +
      '</article>' +
      '<div class="grid grid-cols-1 md:grid-cols-3 gap-gutter-md">' +
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-sm">' +
          '<header class="flex items-center gap-gutter-sm">' +
            '<span class="material-symbols-outlined text-primary text-title-lg" aria-hidden="true">menu_book</span>' +
            '<h4 class="font-headline text-title-md text-primary">나에게 맞는 공부법 · 집중 전략</h4>' +
          '</header>' +
          '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(e.study_strategy || '') + '</p>' +
        '</article>' +
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-sm">' +
          '<header class="flex items-center gap-gutter-sm">' +
            '<span class="material-symbols-outlined text-fire text-title-lg" aria-hidden="true">warning</span>' +
            '<h4 class="font-headline text-title-md text-fire">시험 준비 중 주의할 함정</h4>' +
          '</header>' +
          '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(e.caution || '시험 직전 무리한 방식 변경이나 수면 부족으로 리듬이 깨지지 않도록 주의하세요.') + '</p>' +
        '</article>' +
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-sm">' +
          '<header class="flex items-center gap-gutter-sm">' +
            '<span class="material-symbols-outlined text-primary text-title-lg" aria-hidden="true">tips_and_updates</span>' +
            '<h4 class="font-headline text-title-md text-primary">시험 당일 합격 개운 팁</h4>' +
          '</header>' +
          '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(e.exam_day_tip || '') + '</p>' +
        '</article>' +
      '</div>';
  }

  function renderMonthlyPanel(monthly) {
    const list = Array.isArray(monthly) ? monthly : [];
    detailPanels.monthly.innerHTML = list.map(function (m) {
      const grade = String(m.grade || '무난');
      let badgeClass = 'bg-surface-container-high text-on-surface-variant border-outline-variant';
      if (grade.includes('길')) {
        badgeClass = 'bg-wood-container text-on-wood-container border-wood';
      } else if (grade.includes('주의')) {
        badgeClass = 'bg-fire-container text-on-fire-container border-fire';
      }

      return (
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-gutter-sm">' +
          '<header class="flex items-center justify-between gap-gutter-xs">' +
            '<div class="flex items-baseline gap-gutter-xs">' +
              '<span class="font-headline text-title-lg text-primary">' + escapeHtml(m.month) + '월</span>' +
              '<span class="font-mono text-label-md text-on-surface-variant">' + escapeHtml(m.ganji || '') + '</span>' +
            '</div>' +
            '<span class="font-label text-label-sm px-2 py-0.5 rounded-full border ' + badgeClass + '">' + escapeHtml(grade) + '</span>' +
          '</header>' +
          '<div class="font-label text-label-md text-primary">#' + escapeHtml(String(m.keyword || '').replace(/^#/, '')) + '</div>' +
          '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(m.summary || '') + '</p>' +
        '</article>'
      );
    }).join('');
  }

  function renderLuckyPanel(lucky) {
    const lk = lucky || {};
    const colors = Array.isArray(lk.colors) ? lk.colors : [];
    const avoid = lk.avoid_color || null;
    const nums = Array.isArray(lk.numbers) ? lk.numbers.join(', ') : '3, 8';

    const colorCardsHtml = colors.map(function (c) {
      const hex = sanitizeHex(c.hex);
      return (
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-gutter-sm">' +
          '<div class="flex items-center gap-gutter-md">' +
            '<div class="w-12 h-12 rounded-full border-2 border-primary-container shrink-0" style="background-color: ' + hex + ';"></div>' +
            '<div>' +
              '<h4 class="font-headline text-title-md text-on-surface">' + escapeHtml(c.name || '') + '</h4>' +
              '<div class="flex items-center gap-gutter-xs mt-0.5">' +
                '<span class="font-mono text-label-sm text-on-surface-variant">' + hex + '</span>' +
                '<span class="font-label text-label-sm px-2 py-0.5 rounded-full bg-surface-container-high text-primary">' + escapeHtml(c.element || '') + '</span>' +
              '</div>' +
            '</div>' +
          '</div>' +
          '<p class="font-body text-body-md text-on-surface-variant text-pretty">' + escapeHtml(c.reason || '') + '</p>' +
        '</article>'
      );
    }).join('');

    const avoidHtml = avoid
      ? '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex items-center gap-gutter-md">' +
          '<div class="w-11 h-11 rounded-full border border-error shrink-0" style="background-color: ' + sanitizeHex(avoid.hex) + ';"></div>' +
          '<div>' +
            '<div class="flex items-center gap-gutter-xs">' +
              '<span class="font-label text-label-sm px-2 py-0.5 rounded-full bg-fire-container text-on-fire-container">2027 주의 컬러</span>' +
              '<span class="font-headline text-title-md text-on-surface">' + escapeHtml(avoid.name || '') + '</span>' +
              '<span class="font-mono text-label-sm text-on-surface-variant">' + sanitizeHex(avoid.hex) + '</span>' +
            '</div>' +
            '<p class="font-body text-body-md text-on-surface-variant mt-1">' + escapeHtml(avoid.reason || '') + '</p>' +
          '</div>' +
        '</article>'
      : '';

    detailPanels.lucky.innerHTML =
      '<div class="flex flex-col gap-gutter-sm">' +
        '<h3 class="font-headline text-title-lg text-primary">' + escapeHtml(getSelectedYearMeta().year) + '년 나에게 맞는 행운의 색깔 (용신 보완 기준)</h3>' +
        '<div class="grid grid-cols-1 md:grid-cols-3 gap-gutter-md">' + colorCardsHtml + '</div>' +
      '</div>' +
      avoidHtml +
      '<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-gutter-md">' +
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-1">' +
          '<span class="font-label text-label-md text-on-surface-variant">행운의 숫자</span>' +
          '<span class="font-headline text-headline-md text-primary">' + escapeHtml(nums) + '</span>' +
        '</article>' +
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-1">' +
          '<span class="font-label text-label-md text-on-surface-variant">행운의 방위</span>' +
          '<span class="font-headline text-headline-md text-primary">' + escapeHtml(lk.direction || '동쪽') + '</span>' +
        '</article>' +
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-1">' +
          '<span class="font-label text-label-md text-on-surface-variant">추천 개운 아이템</span>' +
          '<span class="font-body text-body-md text-on-surface">' + escapeHtml(lk.item || '') + '</span>' +
        '</article>' +
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-1">' +
          '<span class="font-label text-label-md text-on-surface-variant">' + escapeHtml(getSelectedYearMeta().year) + ' 개운 습관</span>' +
          '<span class="font-body text-body-md text-on-surface">' + escapeHtml(lk.habit || '') + '</span>' +
        '</article>' +
      '</div>';
  }

  function renderFashionPanel(lucky, saju) {
    if (!detailPanels.fashion) return;
    const lk = lucky || {};
    const colors = Array.isArray(lk.colors) ? lk.colors : [];
    const ysKey = (saju && saju.yongsin && saju.yongsin.yongsin && saju.yongsin.yongsin.key) || 'earth';
    const ysLabel = (saju && saju.yongsin && saju.yongsin.yongsin && saju.yongsin.yongsin.label) || '오행 균형';
    const genderVal = (saju && saju.input && saju.input.gender) || genderType || '여성';
    const genderSlug = genderVal === '남성' ? 'male' : 'female';
    const lookbookUrl = '/assets/fashion_' + genderSlug + '_' + ysKey + '.jpg';

    const f = lk.fashion || {
      mood: '소프트 클래식 미니멀',
      outfit: '용신 기운을 채워주는 차분한 행운 컬러를 상의나 아우터에 배치하고, 뉴트럴 톤 하의로 균형을 잡아 보세요.',
      fabric_fit: '자연스럽게 몸선을 감싸는 탄탄한 니트·코튼·울 소재와 깔끔한 세미 테일러드 핏을 추천합니다.',
      accessory: '과하지 않은 골드 또는 실버 포인트 주얼리와 단정한 가죽 시계·가방이 복을 불러옵니다.',
      special_day_look: '면접·시험·중요한 미팅 날에는 단정한 기본 착장에 행운 컬러 스카프나 이너를 포인트로 더해 보세요.',
    };

    const miniSwatches = colors.map(function (c) {
      const hex = sanitizeHex(c.hex);
      return (
        '<span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-surface-container-lowest border border-outline-variant">' +
          '<span class="w-3.5 h-3.5 rounded-full border border-primary-container" style="background-color: ' + hex + ';"></span>' +
          '<span class="font-label text-label-sm text-on-surface">' + escapeHtml(c.name || '') + '</span>' +
        '</span>'
      );
    }).join('');

    detailPanels.fashion.innerHTML =
      '<div class="grid grid-cols-1 lg:grid-cols-12 gap-gutter-lg items-start">' +
        // 좌측: 2027 맞춤 패션 룩북 이미지 카드 (4칸)
        '<article class="lg:col-span-4 rounded-lg bg-surface-container-lowest border border-primary-container overflow-hidden flex flex-col">' +
          '<div class="relative bg-surface-container-lowest">' +
            '<img src="' + lookbookUrl + '" alt="2027년 ' + escapeHtml(ysLabel) + ' ' + escapeHtml(genderVal) + ' 행운 패션 룩북" class="w-full aspect-[3/4] object-cover object-top">' +
            '<div class="absolute top-3 left-3 flex flex-wrap gap-1.5">' +
              '<span class="font-label text-label-sm px-2.5 py-1 rounded-full bg-surface-container-lowest/90 border border-primary text-primary backdrop-blur-sm">' +
                escapeHtml(getSelectedYearMeta().year) + ' ' + escapeHtml(ysLabel) + ' 개운 룩북' +
              '</span>' +
              '<span class="font-label text-label-sm px-2.5 py-1 rounded-full bg-surface-container-lowest/90 border border-outline-variant text-on-surface backdrop-blur-sm">' +
                escapeHtml(genderVal) + ' 추천' +
              '</span>' +
            '</div>' +
          '</div>' +
          '<div class="p-gutter-md bg-surface-container border-t border-outline-variant flex flex-col gap-2">' +
            '<div class="flex items-center justify-between gap-2">' +
              '<span class="font-label text-label-sm text-on-surface-variant">추천 스타일 무드</span>' +
              '<span class="font-headline text-title-md text-primary">' + escapeHtml(f.mood || '개운 모던 스타일') + '</span>' +
            '</div>' +
            (miniSwatches ? '<div class="flex flex-wrap gap-1.5 pt-1">' + miniSwatches + '</div>' : '') +
          '</div>' +
        '</article>' +

        // 우측: 상세 스타일링 가이드 4개 카드 (8칸)
        '<div class="lg:col-span-8 flex flex-col gap-gutter-md">' +
          '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-1">' +
            '<div class="flex items-center gap-gutter-sm">' +
              '<span class="material-symbols-outlined text-primary text-title-lg" aria-hidden="true">checkroom</span>' +
              '<h3 class="font-headline text-title-lg text-primary">' + escapeHtml(getSelectedYearMeta().year) + '년 행운과 복이 들어오는 코디 포인트</h3>' +
            '</div>' +
            '<p class="font-body text-body-md text-on-surface-variant">사주에서 가장 필요한 용신(' + escapeHtml(ysLabel) + ') 기운과 ' + escapeHtml(getSelectedYearMeta().fullLabel) + '의 조화를 살려, 입었을 때 인상이 밝아지고 귀인운·성사운이 따르는 스타일을 제안합니다.</p>' +
          '</article>' +
          '<div class="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">' +
            '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-sm">' +
              '<header class="flex items-center gap-gutter-sm">' +
                '<span class="material-symbols-outlined text-primary text-title-lg" aria-hidden="true">styler</span>' +
                '<h4 class="font-headline text-title-md text-primary">추천 컬러 매치 · 데일리 코디</h4>' +
              '</header>' +
              '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(f.outfit || '') + '</p>' +
            '</article>' +
            '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-sm">' +
              '<header class="flex items-center gap-gutter-sm">' +
                '<span class="material-symbols-outlined text-primary text-title-lg" aria-hidden="true">texture</span>' +
                '<h4 class="font-headline text-title-md text-primary">복을 부르는 소재 · 핏(실루엣)</h4>' +
              '</header>' +
              '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(f.fabric_fit || '') + '</p>' +
            '</article>' +
            '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-sm">' +
              '<header class="flex items-center gap-gutter-sm">' +
                '<span class="material-symbols-outlined text-primary text-title-lg" aria-hidden="true">diamond</span>' +
                '<h4 class="font-headline text-title-md text-primary">행운 액세서리 · 포인트 아이템</h4>' +
              '</header>' +
              '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(f.accessory || '') + '</p>' +
            '</article>' +
            '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-sm">' +
              '<header class="flex items-center gap-gutter-sm">' +
                '<span class="material-symbols-outlined text-primary text-title-lg" aria-hidden="true">event_available</span>' +
                '<h4 class="font-headline text-title-md text-primary">중요한 날(면접·시험·미팅) 추천 룩</h4>' +
              '</header>' +
              '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(f.special_day_look || '') + '</p>' +
            '</article>' +
          '</div>' +
        '</div>' +
      '</div>';
  }

  function renderDeep2027Section(yearlyDeep, saju) {
    if (!deep2027Content) return;
    const yd = yearlyDeep || {};
    const ym = (saju && saju.target_year_meta) || getSelectedYearMeta();
    const ty = ym.year || 2027;
    const fy = ym.full_label || ym.fullLabel || (ty + '년');
    const dayDisplay = (saju && saju.day_pillar_display) || '';
    const ysLabel = (saju && saju.yongsin && saju.yongsin.yongsin && saju.yongsin.yongsin.label) || '';
    if (deep2027PillarBadge && dayDisplay) {
      deep2027PillarBadge.textContent = dayDisplay + ' 일주' + (ysLabel ? ' · 용신 ' + ysLabel : '');
    }

    deep2027Content.innerHTML =
      // 1. 전체 총운
      '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-sm">' +
        '<header class="flex items-center gap-gutter-sm">' +
          '<span class="font-mono text-label-md px-2 py-0.5 rounded bg-primary text-on-primary">01</span>' +
          '<h3 class="font-headline text-title-lg text-primary">' + escapeHtml(fy) + ' × 내 사주의 전체 흐름</h3>' +
        '</header>' +
        '<p class="font-body text-body-lg text-on-surface leading-relaxed text-pretty">' + escapeHtml(yd.overview || '') + '</p>' +
      '</article>' +
      // 2. 상반기 vs 하반기
      '<div class="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">' +
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-sm">' +
          '<header class="flex items-center gap-gutter-sm">' +
            '<span class="font-mono text-label-md px-2 py-0.5 rounded bg-surface-container-high border border-primary-container text-primary">02-A</span>' +
            '<h3 class="font-headline text-title-md text-on-surface">' + ty + '년 상반기 (1월 ~ 6월) 흐름</h3>' +
          '</header>' +
          '<p class="font-body text-body-md text-on-surface leading-relaxed text-pretty">' + escapeHtml(yd.first_half || '') + '</p>' +
        '</article>' +
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-sm">' +
          '<header class="flex items-center gap-gutter-sm">' +
            '<span class="font-mono text-label-md px-2 py-0.5 rounded bg-surface-container-high border border-primary-container text-primary">02-B</span>' +
            '<h3 class="font-headline text-title-md text-on-surface">' + ty + '년 하반기 (7월 ~ 12월) 흐름</h3>' +
          '</header>' +
          '<p class="font-body text-body-md text-on-surface leading-relaxed text-pretty">' + escapeHtml(yd.second_half || '') + '</p>' +
        '</article>' +
      '</div>' +
      // 3. 핵심 기회 vs 주의할 변수
      '<div class="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">' +
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-sm">' +
          '<header class="flex items-center gap-gutter-sm">' +
            '<span class="material-symbols-outlined text-wood text-title-lg" aria-hidden="true">trending_up</span>' +
            '<h3 class="font-headline text-title-md text-wood">' + ty + '년 가장 크게 열리는 기회</h3>' +
          '</header>' +
          '<p class="font-body text-body-md text-on-surface leading-relaxed text-pretty">' + escapeHtml(yd.key_opportunity || '') + '</p>' +
        '</article>' +
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-sm">' +
          '<header class="flex items-center gap-gutter-sm">' +
            '<span class="material-symbols-outlined text-fire text-title-lg" aria-hidden="true">shield</span>' +
            '<h3 class="font-headline text-title-md text-fire">미리 알고 피해야 할 변수</h3>' +
          '</header>' +
          '<p class="font-body text-body-md text-on-surface leading-relaxed text-pretty">' + escapeHtml(yd.key_caution || '') + '</p>' +
        '</article>' +
      '</div>' +
      // 4. 청운의 핵심 조언
      '<article class="rounded-lg bg-surface-container-lowest border border-primary p-gutter-lg flex flex-col gap-gutter-xs">' +
        '<div class="flex items-center gap-gutter-sm">' +
          '<span class="material-symbols-outlined text-primary text-title-lg" aria-hidden="true">auto_awesome</span>' +
          '<h3 class="font-headline text-title-md text-primary">청운(靑雲)이 전하는 ' + ty + '년 핵심 조언</h3>' +
        '</div>' +
        '<p class="font-body text-body-lg text-on-surface leading-relaxed text-pretty">' + escapeHtml(yd.closing_advice || '') + '</p>' +
      '</article>';

    if (deep2027Empty) deep2027Empty.hidden = true;
    if (deep2027Loading) deep2027Loading.hidden = true;
    deep2027Content.hidden = false;
  }

  function renderNameSajuSection(nameReading, saju) {
    if (!nameSajuSection || !nameSajuContent) return;
    const ns = saju && saju.name_saju;
    if (!ns) {
      nameSajuSection.hidden = true;
      return;
    }

    nameSajuSection.hidden = false;
    if (nameSajuBadge) {
      nameSajuBadge.textContent = ns.harmony_label + ' · 조화 지수 ' + ns.harmony_score + '점';
    }

    const charsHtml = (ns.chars || []).map(function (c, idx) {
      const st = ELEMENT_STYLE[c.element] || ELEMENT_STYLE.none;
      const arrow = idx < ns.chars.length - 1
        ? '<span class="material-symbols-outlined text-outline text-title-md" aria-hidden="true">arrow_forward</span>'
        : '';
      return (
        '<div class="rounded-lg bg-surface-container-high border border-outline-variant px-4 py-2.5 flex flex-col items-center gap-1 min-w-[78px]">' +
          '<span class="font-headline text-headline-md ' + st.text + '">' + escapeHtml(c.char) + '</span>' +
          '<span class="font-label text-label-sm px-2 py-0.5 rounded-full ' + st.bg + ' ' + st.onBg + '">' +
            escapeHtml((c.chosung !== '-' ? c.chosung + ' · ' : '') + c.element_label) +
          '</span>' +
        '</div>' + arrow
      );
    }).join('');

    const readingHtml = nameReading
      ? '<div class="grid grid-cols-1 md:grid-cols-3 gap-gutter-md">' +
          '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-gutter-xs">' +
            '<h3 class="font-headline text-title-md text-primary">이름 × 사주 궁합 총평</h3>' +
            '<p class="font-body text-body-md text-on-surface leading-relaxed text-pretty">' + escapeHtml(nameReading.summary || '') + '</p>' +
          '</article>' +
          '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-gutter-xs">' +
            '<h3 class="font-headline text-title-md text-primary">이름이 부르는 복 · 인상</h3>' +
            '<p class="font-body text-body-md text-on-surface leading-relaxed text-pretty">' + escapeHtml(nameReading.social_image || '') + '</p>' +
          '</article>' +
          '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-gutter-xs">' +
            '<h3 class="font-headline text-title-md text-primary">' + escapeHtml(getSelectedYearMeta().year) + '년 이름 개운 활용 팁</h3>' +
            '<p class="font-body text-body-md text-on-surface leading-relaxed text-pretty">' + escapeHtml(nameReading.tip_2027 || '') + '</p>' +
          '</article>' +
        '</div>'
      : '';

    nameSajuContent.innerHTML =
      '<div class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col md:flex-row md:items-center justify-between gap-gutter-md">' +
        '<div class="flex flex-wrap items-center gap-gutter-sm">' + charsHtml + '</div>' +
        '<div class="flex flex-col gap-1 min-w-[200px]">' +
          '<div class="flex items-center justify-between text-label-md">' +
            '<span class="font-label text-on-surface-variant">사주 용신 · 발음오행 조화도</span>' +
            '<span class="font-mono text-primary tabular-nums">' + ns.harmony_score + '점</span>' +
          '</div>' +
          '<div class="h-2.5 rounded-full bg-surface-container-highest overflow-hidden">' +
            '<div class="h-full rounded-full bg-primary transition-all duration-500" style="width: ' + ns.harmony_score + '%;"></div>' +
          '</div>' +
        '</div>' +
      '</div>' +
      readingHtml;
  }

  function renderCareerPanel(careerGuide, saju) {
    if (!detailPanels.career) return;
    const cg = careerGuide || {};
    const ca = (saju && saju.career_aptitude) || {
      dominant_group: '식상',
      suitable_industries: '기획 · 전문직 · 콘텐츠',
      track_ratios: { organization: 34, specialist: 36, business: 30 },
    };
    const ratios = ca.track_ratios || { organization: 34, specialist: 36, business: 30 };
    const jobs = Array.isArray(cg.top_jobs) ? cg.top_jobs : [];

    const tracks = [
      { label: '직장 · 조직 리더형', pct: ratios.organization || 33, bar: 'bg-water' },
      { label: '전문직 · 자격/연구형', pct: ratios.specialist || 34, bar: 'bg-primary' },
      { label: '사업 · 프리랜서형', pct: ratios.business || 33, bar: 'bg-wood' },
    ];

    const trackBarsHtml = tracks.map(function (t) {
      return (
        '<div class="grid grid-cols-12 items-center gap-gutter-sm">' +
          '<div class="col-span-5 sm:col-span-4 font-label text-label-md text-on-surface">' + escapeHtml(t.label) + '</div>' +
          '<div class="col-span-5 sm:col-span-6 h-3 rounded-full bg-surface-container-highest overflow-hidden">' +
            '<div class="h-full rounded-full ' + t.bar + ' transition-all duration-500" style="width: ' + t.pct + '%;"></div>' +
          '</div>' +
          '<div class="col-span-2 text-right font-mono text-mono-md text-primary tabular-nums">' + t.pct + '%</div>' +
        '</div>'
      );
    }).join('');

    const jobsHtml = jobs.map(function (job, idx) {
      return (
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-gutter-xs">' +
          '<div class="flex items-center justify-between gap-2">' +
            '<div class="flex items-center gap-2">' +
              '<span class="font-mono text-label-sm px-2 py-0.5 rounded bg-primary text-on-primary">TOP ' + (idx + 1) + '</span>' +
              '<h4 class="font-headline text-title-md text-on-surface">' + escapeHtml(job.title || '') + '</h4>' +
            '</div>' +
            '<span class="font-label text-label-sm px-2 py-0.5 rounded-full bg-surface-container-high border border-primary-container text-primary shrink-0">' + escapeHtml(job.category || '') + '</span>' +
          '</div>' +
          '<p class="font-body text-body-md text-on-surface-variant text-pretty">' + escapeHtml(job.reason || '') + '</p>' +
        '</article>'
      );
    }).join('');

    detailPanels.career.innerHTML =
      '<article class="rounded-lg bg-surface-container border border-primary-container p-gutter-lg flex flex-col gap-gutter-md">' +
        '<div class="flex flex-col md:flex-row md:items-center justify-between gap-gutter-sm">' +
          '<div class="flex items-center gap-gutter-sm">' +
            '<div class="w-11 h-11 rounded-full bg-surface-container-high border border-primary flex items-center justify-center text-primary shrink-0">' +
              '<span class="material-symbols-outlined text-headline-md" aria-hidden="true">work_outline</span>' +
            '</div>' +
            '<div>' +
              '<h3 class="font-headline text-title-lg text-primary">' + escapeHtml(cg.type_title || ca.type_title || '사주 맞춤 천직 유형') + '</h3>' +
              '<p class="font-label text-label-md text-on-surface-variant">발달 십성: ' + escapeHtml(ca.dominant_group || '') + ' · 유망 분야: ' + escapeHtml(ca.suitable_industries || '') + '</p>' +
            '</div>' +
          '</div>' +
        '</div>' +
        '<p class="font-body text-body-lg text-on-surface leading-relaxed text-pretty">' + escapeHtml(cg.summary || '') + '</p>' +
        '<div class="rounded bg-surface-container-lowest border border-outline-variant p-gutter-md flex flex-col gap-gutter-sm">' +
          '<div class="font-label text-label-sm text-primary">일하는 방식 · 커리어 트랙 적합도</div>' +
          trackBarsHtml +
        '</div>' +
      '</article>' +
      '<div class="flex flex-col gap-gutter-sm">' +
        '<h3 class="font-headline text-title-lg text-primary">사주에 잘 맞는 추천 직업 TOP 5</h3>' +
        '<div class="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">' + jobsHtml + '</div>' +
      '</div>' +
      '<div class="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">' +
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-xs">' +
          '<header class="flex items-center gap-2">' +
            '<span class="material-symbols-outlined text-wood text-title-lg" aria-hidden="true">thumb_up</span>' +
            '<h4 class="font-headline text-title-md text-wood">능력이 폭발하는 업무 환경</h4>' +
          '</header>' +
          '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(cg.work_env || '') + '</p>' +
        '</article>' +
        '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-lg flex flex-col gap-gutter-xs">' +
          '<header class="flex items-center gap-2">' +
            '<span class="material-symbols-outlined text-fire text-title-lg" aria-hidden="true">block</span>' +
            '<h4 class="font-headline text-title-md text-fire">피하면 좋은 업무 스타일</h4>' +
          '</header>' +
          '<p class="font-body text-body-md text-on-surface text-pretty">' + escapeHtml(cg.avoid_style || '') + '</p>' +
        '</article>' +
      '</div>';
  }

  function renderDetailAll(payload, key) {
    const saju = payload.saju || currentSajuData;
    const det = payload.detail || {};
    renderNameSajuSection(det.name_reading, saju);
    renderDeep2027Section(det.yearly_deep, saju);
    renderCorePanel(saju, det.daeun_insight);
    renderAreasPanel(det.areas);
    renderCareerPanel(det.career_guide, saju);
    renderExamPanel(det.exam, saju);
    renderMonthlyPanel(det.monthly);
    renderLuckyPanel(det.lucky);
    renderFashionPanel(det.lucky, saju);

    if (detailSourceBadge) {
      detailSourceBadge.hidden = false;
      detailSourceBadge.textContent = payload.ai_source === 'gemini' ? 'Gemini AI 심층 분석' : '만세력 기본 심층 분석';
    }

    hasDetailData = true;
    lastDetailKey = key;
    if (detailEmpty) detailEmpty.hidden = true;
    switchDetailTab(activeDetailTab);
  }

  function setDetailLoadingState(loading) {
    isLoadingDetail = loading;
    if (btnLoadDetail) {
      btnLoadDetail.disabled = loading;
      btnLoadDetail.classList.toggle('opacity-70', loading);
      btnLoadDetail.innerHTML = loading
        ? '<span class="material-symbols-outlined text-title-md animate-spin-slow" aria-hidden="true">progress_activity</span><span class="font-label text-label-lg">심층 운세 분석 중...</span>'
        : '<span class="material-symbols-outlined text-title-md" aria-hidden="true">spark</span><span class="font-label text-label-lg">AI 상세 운세 다시 불러오기</span>';
    }
    if (detailLoading) detailLoading.hidden = !loading;
    if (detailEmpty) detailEmpty.hidden = loading || hasDetailData;
    if (deep2027Loading) deep2027Loading.hidden = !loading;
    if (deep2027Empty) deep2027Empty.hidden = loading || hasDetailData;
    if (deep2027Content) deep2027Content.hidden = loading || !hasDetailData;
    if (nameSajuLoading) nameSajuLoading.hidden = !(loading && currentSajuData && currentSajuData.name_saju);
    Object.keys(detailPanels).forEach(function (key) {
      if (!detailPanels[key]) return;
      detailPanels[key].hidden = loading || !hasDetailData || key !== activeDetailTab;
    });
  }

  async function requestDetailAnalysis(forceRefresh) {
    if (isLoadingDetail) return;
    const req = getCurrentInputPayload();
    if (!req.birth_date) {
      showFeedback('생년월일을 먼저 입력해 주세요.');
      return;
    }
    const key = getInputKey(req);
    if (!forceRefresh && hasDetailData && key === lastDetailKey) {
      return;
    }
    if (!forceRefresh) {
      const cached = findCachedEntry(req);
      if (cached && cached.detail) {
        renderDetailAll(cached.detail, key);
        return;
      }
    }

    setDetailLoadingState(true);
    try {
      const res = await fetch('/api/saju/detail', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(req),
      });
      const payload = await res.json();
      if (!res.ok) {
        throw new Error(payload.detail || '상세 운세 풀이 중 오류가 발생했습니다.');
      }

      renderDetailAll(payload, key);
      upsertHistoryEntry(req, { detail: payload });
    } catch (err) {
      showFeedback(err.message || '상세 운세 불러오기에 실패했습니다.', 5000);
    } finally {
      setDetailLoadingState(false);
      switchDetailTab(activeDetailTab);
    }
  }

  detailTabBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      const tabName = btn.getAttribute('data-detail-tab');
      switchDetailTab(tabName);
      if (!hasDetailData || getInputKey(getCurrentInputPayload()) !== lastDetailKey) {
        requestDetailAnalysis(false);
      }
    });
  });

  if (btnLoadDetail) {
    btnLoadDetail.addEventListener('click', function () {
      requestDetailAnalysis(true);
    });
  }

  if (btnJumpDeep2027 && deep2027Section) {
    btnJumpDeep2027.addEventListener('click', function () {
      deep2027Section.scrollIntoView({ behavior: 'smooth', block: 'start' });
      if (!hasDetailData || getInputKey(getCurrentInputPayload()) !== lastDetailKey) {
        requestDetailAnalysis(false);
      }
    });
  }

  // --- 오늘의 운세 (일진) ---
  function renderDailyFortune(payload) {
    if (!dailyContent) return;
    const iljin = payload.iljin || {};
    const d = payload.daily || {};

    if (dailyIljinBadge) {
      dailyIljinBadge.hidden = false;
      dailyIljinBadge.textContent = (iljin.date_str || '') + ' (' + (iljin.weekday || '') + ') · ' + (iljin.iljin_display || '');
    }

    const tagsHtml = (iljin.tags || []).map(function (t) {
      return '<span class="font-label text-label-sm px-2.5 py-0.5 rounded-full bg-surface-container-high border border-primary-container text-primary">' + escapeHtml(t) + '</span>';
    }).join('');

    dailyContent.innerHTML =
      '<div class="rounded-lg bg-surface-container border border-primary-container p-gutter-md flex flex-col gap-gutter-sm">' +
        '<div class="flex flex-col md:flex-row md:items-center justify-between gap-2">' +
          '<div class="flex flex-wrap items-center gap-2">' +
            '<span class="font-headline text-title-md text-primary">' + escapeHtml(d.headline || '') + '</span>' +
            tagsHtml +
          '</div>' +
          '<span class="font-mono text-title-md text-primary tabular-nums shrink-0">' + escapeHtml(iljin.score || 80) + '점 · ' + escapeHtml(iljin.grade || '길') + '</span>' +
        '</div>' +
        '<p class="font-body text-body-md text-on-surface leading-relaxed text-pretty">' + escapeHtml(d.summary || '') + '</p>' +
        '<div class="grid grid-cols-1 md:grid-cols-3 gap-gutter-sm pt-gutter-xs border-t border-outline-variant">' +
          '<div class="rounded bg-surface-container-lowest border border-outline-variant p-gutter-sm"><div class="font-label text-label-sm text-primary mb-0.5">재물 · 일 · 학업</div><p class="font-body text-body-md text-on-surface-variant">' + escapeHtml(d.money_work || '') + '</p></div>' +
          '<div class="rounded bg-surface-container-lowest border border-outline-variant p-gutter-sm"><div class="font-label text-label-sm text-primary mb-0.5">애정 · 대인관계</div><p class="font-body text-body-md text-on-surface-variant">' + escapeHtml(d.love_people || '') + '</p></div>' +
          '<div class="rounded bg-surface-container-lowest border border-outline-variant p-gutter-sm"><div class="font-label text-label-sm text-fire mb-0.5">오늘 조심할 점 · 행운 시간</div><p class="font-body text-body-md text-on-surface-variant">' + escapeHtml(d.caution || '') + ' <span class="text-primary">(' + escapeHtml(iljin.lucky_time || '') + ')</span></p></div>' +
        '</div>' +
      '</div>';

    if (dailyEmpty) dailyEmpty.hidden = true;
    if (dailyLoading) dailyLoading.hidden = true;
    dailyContent.hidden = false;
  }

  async function requestDailyFortune() {
    if (isLoadingDaily) return;
    const req = getCurrentInputPayload();
    if (!req.birth_date) {
      showFeedback('생년월일 8자리를 먼저 입력해 주세요.');
      return;
    }
    isLoadingDaily = true;
    if (dailyEmpty) dailyEmpty.hidden = true;
    if (dailyLoading) dailyLoading.hidden = false;
    if (dailyContent) dailyContent.hidden = true;

    try {
      const res = await fetch('/api/saju/daily', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(req),
      });
      const payload = await res.json();
      if (!res.ok) throw new Error(payload.detail || '오늘의 운세 조회 실패');
      renderDailyFortune(payload);
    } catch (err) {
      if (dailyLoading) dailyLoading.hidden = true;
      if (dailyEmpty) dailyEmpty.hidden = false;
      showFeedback(err.message || '오늘의 운세를 불러오지 못했습니다.');
    } finally {
      isLoadingDaily = false;
    }
  }

  if (btnLoadDaily) {
    btnLoadDaily.addEventListener('click', function () {
      requestDailyFortune();
    });
  }

  // --- 두 사람 사주 궁합 보기 ---
  compatRelBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      compatRelation = btn.getAttribute('data-rel') || '연인 · 썸';
      compatRelBtns.forEach(function (b) {
        const active = b === btn;
        b.setAttribute('aria-pressed', active ? 'true' : 'false');
        if (active) {
          b.className = 'compat-rel-btn px-3 py-1.5 rounded-full bg-primary text-on-primary font-label text-label-md transition-colors';
        } else {
          b.className = 'compat-rel-btn px-3 py-1.5 rounded-full bg-surface-container border border-outline-variant text-on-surface-variant hover:text-primary font-label text-label-md transition-colors';
        }
      });
    });
  });

  if (partnerBtnSolar && partnerBtnLunar) {
    partnerBtnSolar.addEventListener('click', function () {
      partnerCalendarType = '양력';
      setTogglePair(partnerBtnSolar, partnerBtnLunar);
    });
    partnerBtnLunar.addEventListener('click', function () {
      partnerCalendarType = '음력';
      setTogglePair(partnerBtnLunar, partnerBtnSolar);
    });
  }

  if (partnerBtnMale && partnerBtnFemale) {
    partnerBtnMale.addEventListener('click', function () {
      partnerGenderType = '남성';
      setTogglePair(partnerBtnMale, partnerBtnFemale);
    });
    partnerBtnFemale.addEventListener('click', function () {
      partnerGenderType = '여성';
      setTogglePair(partnerBtnFemale, partnerBtnMale);
    });
  }

  if (partnerTimeUnknown && partnerBirthTime) {
    partnerTimeUnknown.addEventListener('change', function () {
      partnerBirthTime.disabled = partnerTimeUnknown.checked;
      partnerBirthTime.classList.toggle('opacity-50', partnerTimeUnknown.checked);
    });
  }

  if (partnerBirthDate) {
    partnerBirthDate.addEventListener('focus', function () {
      if (partnerBirthDate.value) partnerBirthDate.select();
    });
    partnerBirthDate.addEventListener('input', function () {
      const formatted = formatBirthDateTyping(partnerBirthDate.value);
      if (partnerBirthDate.value !== formatted) partnerBirthDate.value = formatted;
    });
  }

  function renderCompatResult(payload) {
    if (!compatResult) return;
    const pa = payload.person_a || {};
    const pb = payload.person_b || {};
    const c = payload.compat || {};
    const ai = payload.ai || {};
    const tagsHtml = (c.tags || []).map(function (t) {
      return '<span class="font-label text-label-sm px-2.5 py-1 rounded-full bg-surface-container-high border border-primary-container text-primary">#' + escapeHtml(t) + '</span>';
    }).join('');

    compatResult.innerHTML =
      '<div class="grid grid-cols-1 lg:grid-cols-12 gap-gutter-md items-start">' +
        // 좌측: 저장 가능한 두 사람 궁합 카드 (5칸)
        '<div class="lg:col-span-5 flex flex-col gap-gutter-sm">' +
          '<div id="compat-card-capture" class="rounded-lg bg-surface-container-lowest border border-primary p-gutter-lg flex flex-col gap-gutter-md">' +
            '<div class="flex items-center justify-between gap-2">' +
              '<span class="font-label text-label-sm px-2.5 py-0.5 rounded-full bg-surface-container-high border border-primary-container text-primary">' + escapeHtml(c.relation_type || '사주 궁합') + '</span>' +
              '<span class="font-mono text-label-sm text-on-surface-variant">' + escapeHtml(getSelectedYearMeta().year) + ' 청운 궁합 카드</span>' +
            '</div>' +
            '<div class="grid grid-cols-3 items-center text-center gap-2 py-2">' +
              '<div class="rounded bg-surface-container border border-outline-variant p-2.5">' +
                '<div class="font-label text-label-sm text-on-surface-variant">' + escapeHtml(pa.name || '나') + '</div>' +
                '<div class="font-headline text-title-md text-primary mt-0.5">' + escapeHtml(pa.day_pillar || '') + '</div>' +
              '</div>' +
              '<div class="flex flex-col items-center">' +
                '<span class="font-headline text-headline-lg text-primary tabular-nums">' + escapeHtml(c.score || 85) + '점</span>' +
                '<span class="font-label text-[11px] text-primary">' + escapeHtml(c.grade || '') + '</span>' +
              '</div>' +
              '<div class="rounded bg-surface-container border border-outline-variant p-2.5">' +
                '<div class="font-label text-label-sm text-on-surface-variant">' + escapeHtml(pb.name || '상대방') + '</div>' +
                '<div class="font-headline text-title-md text-primary mt-0.5">' + escapeHtml(pb.day_pillar || '') + '</div>' +
              '</div>' +
            '</div>' +
            '<blockquote class="font-headline text-title-lg text-on-surface text-center text-balance py-1">“' + escapeHtml(ai.one_line || '') + '”</blockquote>' +
            '<div class="flex flex-wrap justify-center gap-1.5">' + tagsHtml + '</div>' +
            '<div class="pt-gutter-sm border-t border-outline-variant flex items-center justify-between">' +
              '<span class="font-mono text-[11px] text-primary/80">cheongun-saju.onrender.com</span>' +
              '<span class="px-2 py-0.5 rounded-sm border border-primary-container font-headline text-label-sm text-primary">청운인(印)</span>' +
            '</div>' +
          '</div>' +
          '<button type="button" id="btn-save-compat-card" class="w-full inline-flex items-center justify-center gap-2 px-gutter-md py-gutter-sm min-h-[42px] rounded bg-primary text-on-primary hover:bg-primary-container font-label text-label-lg transition-colors">' +
            '<span class="material-symbols-outlined text-title-md" aria-hidden="true">download</span>' +
            '<span>궁합 카드 PNG 저장하기</span>' +
          '</button>' +
        '</div>' +
        // 우측: 궁합 심층 풀이 4개 카드 (7칸)
        '<div class="lg:col-span-7 grid grid-cols-1 md:grid-cols-2 gap-gutter-md">' +
          '<article class="md:col-span-2 rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-1">' +
            '<h3 class="font-headline text-title-md text-primary">두 사람 사주 궁합 총평</h3>' +
            '<p class="font-body text-body-md text-on-surface leading-relaxed text-pretty">' + escapeHtml(ai.summary || '') + '</p>' +
          '</article>' +
          '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-1">' +
            '<h4 class="font-headline text-title-md text-wood">서로의 강점 · 시너지</h4>' +
            '<p class="font-body text-body-md text-on-surface leading-relaxed text-pretty">' + escapeHtml(ai.strength || '') + '</p>' +
          '</article>' +
          '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-1">' +
            '<h4 class="font-headline text-title-md text-fire">갈등 포인트 · 주의할 점</h4>' +
            '<p class="font-body text-body-md text-on-surface leading-relaxed text-pretty">' + escapeHtml(ai.caution || '') + '</p>' +
          '</article>' +
          '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-1">' +
            '<h4 class="font-headline text-title-md text-primary">관계가 깊어지는 조언</h4>' +
            '<p class="font-body text-body-md text-on-surface leading-relaxed text-pretty">' + escapeHtml(ai.advice || '') + '</p>' +
          '</article>' +
          '<article class="rounded-lg bg-surface-container border border-outline-variant p-gutter-md flex flex-col gap-1">' +
            '<h4 class="font-headline text-title-md text-primary">' + escapeHtml(getSelectedYearMeta().year) + '년 두 사람의 관계 흐름</h4>' +
            '<p class="font-body text-body-md text-on-surface leading-relaxed text-pretty">' + escapeHtml(ai.year_flow || '') + '</p>' +
          '</article>' +
        '</div>' +
      '</div>';

    compatResult.hidden = false;

    const saveCompatBtn = document.getElementById('btn-save-compat-card');
    if (saveCompatBtn) {
      saveCompatBtn.addEventListener('click', async function () {
        const el = document.getElementById('compat-card-capture');
        if (!el || typeof window.html2canvas !== 'function') return;
        try {
          if (document.fonts && document.fonts.ready) await document.fonts.ready;
          const canvas = await window.html2canvas(el, { scale: 2, backgroundColor: '#070E1F', useCORS: true, logging: false });
          const link = document.createElement('a');
          link.download = '청운_궁합카드_' + (pa.name || '나') + '_' + (pb.name || '상대방') + '.png';
          link.href = canvas.toDataURL('image/png');
          document.body.appendChild(link);
          link.click();
          document.body.removeChild(link);
          showFeedback('두 사람 궁합 카드가 PNG 이미지로 저장되었습니다.');
        } catch (err) {
          showFeedback('궁합 카드 저장 중 오류가 발생했습니다.');
        }
      });
    }
  }

  if (compatForm) {
    compatForm.addEventListener('submit', async function (e) {
      e.preventDefault();
      if (isLoadingCompat) return;
      const meReq = getCurrentInputPayload();
      if (!meReq.birth_date) {
        showFeedback('먼저 상단에서 나의 생년월일 8자리를 입력해 주세요.');
        if (birthDate) birthDate.focus();
        return;
      }
      const partnerDate = normalizeBirthDate(partnerBirthDate ? partnerBirthDate.value : '');
      if (!partnerDate) {
        showFeedback('상대방 생년월일 8자리를 입력해 주세요. (예: 19940520)');
        if (partnerBirthDate) partnerBirthDate.focus();
        return;
      }

      isLoadingCompat = true;
      if (btnCompatAnalyze) btnCompatAnalyze.disabled = true;
      if (compatLoading) compatLoading.hidden = false;
      if (compatResult) compatResult.hidden = true;

      try {
        const res = await fetch('/api/saju/compatibility', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            person_a: meReq,
            person_b: {
              user_name: (partnerNameInput ? partnerNameInput.value : '').trim(),
              target_year: meReq.target_year,
              birth_date: partnerDate,
              calendar_type: partnerCalendarType,
              is_leap_month: false,
              birth_time: partnerBirthTime ? partnerBirthTime.value : '사시',
              time_unknown: partnerTimeUnknown ? partnerTimeUnknown.checked : true,
              gender: partnerGenderType,
            },
            relation_type: compatRelation,
          }),
        });
        const payload = await res.json();
        if (!res.ok) throw new Error(payload.detail || '궁합 분석 중 오류가 발생했습니다.');
        renderCompatResult(payload);
      } catch (err) {
        showFeedback(err.message || '궁합 분석에 실패했습니다.', 5000);
      } finally {
        isLoadingCompat = false;
        if (btnCompatAnalyze) btnCompatAnalyze.disabled = false;
        if (compatLoading) compatLoading.hidden = true;
      }
    });
  }

  // --- AI 1:1 심층 상담 (Q&A) ---
  function appendQaBubble(role, text, badgeText) {
    if (!qaMessages) return;
    const isUser = role === 'user';
    const html = isUser
      ? '<div class="flex justify-end">' +
          '<div class="rounded-lg bg-primary text-on-primary px-gutter-md py-gutter-sm max-w-2xl">' +
            '<p class="font-body text-body-md whitespace-pre-line">' + escapeHtml(text) + '</p>' +
          '</div>' +
        '</div>'
      : '<div class="flex items-start gap-gutter-sm">' +
          '<div class="w-8 h-8 rounded-full bg-surface-container-high border border-primary-container flex items-center justify-center text-primary shrink-0">' +
            '<span class="material-symbols-outlined text-body-lg" aria-hidden="true">nights_stay</span>' +
          '</div>' +
          '<div class="rounded-lg bg-surface-container border border-outline-variant px-gutter-md py-gutter-sm max-w-3xl">' +
            '<div class="flex items-center gap-2 mb-1">' +
              '<span class="font-label text-label-sm text-primary">청운(靑雲) AI 사주 상담가</span>' +
              (badgeText ? '<span class="font-label text-[11px] px-2 py-0.5 rounded-full bg-surface-container-high text-on-surface-variant">' + escapeHtml(badgeText) + '</span>' : '') +
            '</div>' +
            '<p class="font-body text-body-md text-on-surface leading-relaxed whitespace-pre-line">' + escapeHtml(text) + '</p>' +
          '</div>' +
        '</div>';

    const wrapper = document.createElement('div');
    wrapper.innerHTML = html;
    const node = wrapper.firstElementChild;
    qaMessages.appendChild(node);
    qaMessages.scrollTop = qaMessages.scrollHeight;
    return node;
  }

  async function submitQaQuestion(questionText) {
    const q = String(questionText || '').trim();
    if (!q || isAskingQa) return;

    const req = getCurrentInputPayload();
    if (!req.birth_date) {
      showFeedback('생년월일을 먼저 입력해 주세요.');
      return;
    }

    isAskingQa = true;
    qaInput.value = '';
    qaInput.disabled = true;
    qaSubmit.disabled = true;
    qaSubmit.classList.add('opacity-70');

    appendQaBubble('user', q);
    const loadingNode = appendQaBubble('assistant', '만세력 명식과 2027년 정미년 기운을 대조해 답변을 작성하고 있습니다...');

    try {
      const res = await fetch('/api/saju/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.assign({}, req, {
          question: q,
          history: qaHistory.slice(-6),
        })),
      });
      const payload = await res.json();
      if (!res.ok) {
        throw new Error(payload.detail || '상담 답변 생성 중 오류가 발생했습니다.');
      }

      if (loadingNode) loadingNode.remove();
      const badge = payload.ai_source === 'gemini' ? 'Gemini AI' : '만세력 기본 상담';
      appendQaBubble('assistant', payload.answer, badge);
      qaHistory.push({ role: 'user', content: q });
      qaHistory.push({ role: 'assistant', content: payload.answer });
    } catch (err) {
      if (loadingNode) loadingNode.remove();
      appendQaBubble('assistant', err.message || '답변을 불러오지 못했습니다. 잠시 후 다시 질문해 주세요.');
    } finally {
      isAskingQa = false;
      qaInput.disabled = false;
      qaSubmit.disabled = false;
      qaSubmit.classList.remove('opacity-70');
      qaInput.focus();
    }
  }

  if (qaForm) {
    qaForm.addEventListener('submit', function (e) {
      e.preventDefault();
      submitQaQuestion(qaInput.value);
    });
  }

  qaPresetBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      submitQaQuestion(btn.textContent.trim());
    });
  });

  if (btnClearQa) {
    btnClearQa.addEventListener('click', function () {
      qaHistory = [];
      if (qaMessages) {
        qaMessages.innerHTML =
          '<div class="flex items-start gap-gutter-sm">' +
            '<div class="w-8 h-8 rounded-full bg-surface-container-high border border-primary-container flex items-center justify-center text-primary shrink-0">' +
              '<span class="material-symbols-outlined text-body-lg" aria-hidden="true">nights_stay</span>' +
            '</div>' +
            '<div class="rounded-lg bg-surface-container border border-outline-variant px-gutter-md py-gutter-sm max-w-3xl">' +
              '<div class="font-label text-label-sm text-primary mb-1">청운(靑雲) AI 사주 상담가</div>' +
              '<p class="font-body text-body-md text-on-surface leading-relaxed">대화가 초기화되었습니다. 사주와 2027년 운세에 대해 궁금한 점을 편하게 질문해 주세요.</p>' +
            '</div>' +
          '</div>';
      }
    });
  }

  // --- 폼 제출, PNG 저장, 공유하기 ---
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    requestSajuAnalysis(true, false);
  });

  btnSaveCard.addEventListener('click', async function () {
    if (typeof window.html2canvas !== 'function') {
      showFeedback('이미지 변환 모듈을 불러오는 중입니다. 잠시 후 다시 시도해 주세요.');
      return;
    }

    const originalHtml = btnSaveCard.innerHTML;
    btnSaveCard.disabled = true;
    btnSaveCard.innerHTML =
      '<span class="material-symbols-outlined text-title-md animate-spin-slow" aria-hidden="true">progress_activity</span>' +
      '<span data-design-text-token="label-lg" class="font-label text-label-lg">이미지 저장 중...</span>';

    try {
      if (document.fonts && document.fonts.ready) {
        await document.fonts.ready;
      }
      const canvas = await window.html2canvas(cardCaptureEl, {
        scale: 2,
        backgroundColor: '#070E1F',
        useCORS: true,
        logging: false,
      });
      const dateSlug = (birthDate.value || 'saju').replace(/-/g, '');
      const link = document.createElement('a');
      link.download = '청운_사주카드_' + dateSlug + '.png';
      link.href = canvas.toDataURL('image/png');
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      showFeedback('나만의 사주 카드가 PNG 이미지로 저장되었습니다.');
    } catch (err) {
      showFeedback('이미지 저장 중 오류가 발생했습니다. 다시 시도해 주세요.');
    } finally {
      btnSaveCard.disabled = false;
      btnSaveCard.innerHTML = originalHtml;
    }
  });

  btnShareCard.addEventListener('click', async function () {
    const shareText =
      '[청운(靑雲) AI 사주 카드]\n' +
      cardPillarBadge.textContent.trim() + ' (' + cardBirthStamp.textContent.trim() + ')\n' +
      cardQuote.textContent.trim() + '\n' +
      Array.from(cardKeywords.querySelectorAll('span')).map(function (s) { return s.textContent.trim(); }).join(' ');

    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(shareText);
        showFeedback('사주 카드 문구가 클립보드에 복사되었습니다.');
      } else {
        showFeedback('공유 문구가 준비되었습니다.');
      }
    } catch (err) {
      showFeedback('클립보드 복사에 실패했습니다. 브라우저 권한을 확인해 주세요.');
    }
  });

  // 초기 로드 시 연도 라벨 동기화 및 최근 조회 기록 표시
  syncYearUI();
  renderRecentHistory();
})();
