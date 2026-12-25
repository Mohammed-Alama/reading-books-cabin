import { PdfViewer } from '/assets/pdf-viewer.js';
import { getWordReadingHint, lookupClientSoftwareMeaning, splitSyllables } from '/assets/word-hints.js';

const el = {
  bookSelect: document.getElementById('bookSelect'),
  sessionInput: document.getElementById('sessionInput'),
  sessionDatalist: document.getElementById('sessionDatalist'),
  chapterSelect: document.getElementById('chapterSelect'),
  prevPageBtn: document.getElementById('prevPageBtn'),
  nextPageBtn: document.getElementById('nextPageBtn'),
  pageInput: document.getElementById('pageInput'),
  pageCountLabel: document.getElementById('pageCountLabel'),
  zoomOutBtn: document.getElementById('zoomOutBtn'),
  zoomInput: document.getElementById('zoomInput'),
  zoomResetBtn: document.getElementById('zoomResetBtn'),
  zoomInBtn: document.getElementById('zoomInBtn'),
  uiZoomOutBtn: document.getElementById('uiZoomOutBtn'),
  uiZoomResetBtn: document.getElementById('uiZoomResetBtn'),
  uiZoomInBtn: document.getElementById('uiZoomInBtn'),
  spotlightBtn: document.getElementById('spotlightBtn'),
  spotlightOverlay: document.getElementById('spotlightOverlay'),
  spotlightTopMask: document.getElementById('spotlightTopMask'),
  spotlightBand: document.getElementById('spotlightBand'),
  spotlightBottomMask: document.getElementById('spotlightBottomMask'),
  spotlightHud: document.getElementById('spotlightHud'),
  spotlightPlayPauseBtn: document.getElementById('spotlightPlayPauseBtn'),
  spotlightPlayPauseLabel: document.getElementById('spotlightPlayPauseLabel'),
  spotlightSlowerBtn: document.getElementById('spotlightSlowerBtn'),
  spotlightFasterBtn: document.getElementById('spotlightFasterBtn'),
  spotlightSpeedLabel: document.getElementById('spotlightSpeedLabel'),
  spotlightSkipBtn: document.getElementById('spotlightSkipBtn'),
  spotlightAutoSkipBtn: document.getElementById('spotlightAutoSkipBtn'),
  spotlightMouseBtn: document.getElementById('spotlightMouseBtn'),
  spotlightCloseBtn: document.getElementById('spotlightCloseBtn'),
  hintsToggleBtn: document.getElementById('hintsToggleBtn'),
  coachModeBtn: document.getElementById('coachModeBtn'),
  coachModeLabel: document.getElementById('coachModeLabel'),
  bookmarkStopBtn: document.getElementById('bookmarkStopBtn'),
  addHintBtn: document.getElementById('addHintBtn'),
  resumeBookmarkBanner: document.getElementById('resumeBookmarkBanner'),
  resumeBookmarkText: document.getElementById('resumeBookmarkText'),
  resumeJumpBtn: document.getElementById('resumeJumpBtn'),
  resumeDismissBtn: document.getElementById('resumeDismissBtn'),
  activeReaderPill: document.getElementById('activeReaderPill'),
  activeReaderName: document.getElementById('activeReaderName'),
  headerTimerBtn: document.getElementById('headerTimerBtn'),
  headerTimerDot: document.getElementById('headerTimerDot'),
  headerTimerLabel: document.getElementById('headerTimerLabel'),
  headerFullDeckLink: document.getElementById('headerFullDeckLink'),
  sidebarFullDeckLink: document.getElementById('sidebarFullDeckLink'),
  sidebarVocabLink: document.getElementById('sidebarVocabLink'),
  sidebarMapLink: document.getElementById('sidebarMapLink'),
  zenBtn: document.getElementById('zenBtn'),
  sidebarToggleBtn: document.getElementById('sidebarToggleBtn'),
  pdfStage: document.getElementById('pdfStage'),
  pdfPagesContainer: document.getElementById('pdfPagesContainer'),
  missingPdfBanner: document.getElementById('missingPdfBanner'),
  missingPdfText: document.getElementById('missingPdfText'),
  pdfLoadingBanner: document.getElementById('pdfLoadingBanner'),
  wordsCountBadge: document.getElementById('wordsCountBadge'),
  tabWords: document.getElementById('tabWords'),
  tabCards: document.getElementById('tabCards'),
  tabSession: document.getElementById('tabSession'),
  capturesFileHint: document.getElementById('capturesFileHint'),
  startDrillBtn: document.getElementById('startDrillBtn'),
  manualAddWordBtn: document.getElementById('manualAddWordBtn'),
  speakDrillCard: document.getElementById('speakDrillCard'),
  drillCounter: document.getElementById('drillCounter'),
  closeDrillBtn: document.getElementById('closeDrillBtn'),
  drillTerm: document.getElementById('drillTerm'),
  drillPos: document.getElementById('drillPos'),
  drillGuide: document.getElementById('drillGuide'),
  drillPlayBtn: document.getElementById('drillPlayBtn'),
  drillSlowBtn: document.getElementById('drillSlowBtn'),
  drillRevealBtn: document.getElementById('drillRevealBtn'),
  drillRevealBox: document.getElementById('drillRevealBox'),
  drillMeaning: document.getElementById('drillMeaning'),
  drillTech: document.getElementById('drillTech'),
  drillArabic: document.getElementById('drillArabic'),
  drillQuote: document.getElementById('drillQuote'),
  drillPrompt: document.getElementById('drillPrompt'),
  drillPrevBtn: document.getElementById('drillPrevBtn'),
  drillNextBtn: document.getElementById('drillNextBtn'),
  exportScopeSelect: document.getElementById('exportScopeSelect'),
  exportIncludeCards: document.getElementById('exportIncludeCards'),
  exportIncludeCloze: document.getElementById('exportIncludeCloze'),
  exportWordsPdfBtn: document.getElementById('exportWordsPdfBtn'),
  exportWordsCsvBtn: document.getElementById('exportWordsCsvBtn'),
  cardsExportPdfBtn: document.getElementById('cardsExportPdfBtn'),
  wordsEmptyState: document.getElementById('wordsEmptyState'),
  wordsList: document.getElementById('wordsList'),
  cardsThisChapterOnly: document.getElementById('cardsThisChapterOnly'),
  cardsAutoSyncPdf: document.getElementById('cardsAutoSyncPdf'),
  cardsChapterFilterLabel: document.getElementById('cardsChapterFilterLabel'),
  miniCardCounter: document.getElementById('miniCardCounter'),
  miniCardEmpty: document.getElementById('miniCardEmpty'),
  miniCardStage: document.getElementById('miniCardStage'),
  miniCardBox: document.getElementById('miniCardBox'),
  miniCardBadge: document.getElementById('miniCardBadge'),
  miniCardFaceHint: document.getElementById('miniCardFaceHint'),
  miniCardQuestion: document.getElementById('miniCardQuestion'),
  miniCardBack: document.getElementById('miniCardBack'),
  miniCardAnswer: document.getElementById('miniCardAnswer'),
  miniCardDiscussion: document.getElementById('miniCardDiscussion'),
  miniCardAnchorBox: document.getElementById('miniCardAnchorBox'),
  miniJumpToPassageBtn: document.getElementById('miniJumpToPassageBtn'),
  miniAnchorLabel: document.getElementById('miniAnchorLabel'),
  miniRelatedBox: document.getElementById('miniRelatedBox'),
  miniRelatedList: document.getElementById('miniRelatedList'),
  miniPrevBtn: document.getElementById('miniPrevBtn'),
  miniFlipBtn: document.getElementById('miniFlipBtn'),
  miniNextBtn: document.getElementById('miniNextBtn'),
  sidebarTimerDisplay: document.getElementById('sidebarTimerDisplay'),
  timerToggleBtn: document.getElementById('timerToggleBtn'),
  timerToggleText: document.getElementById('timerToggleText'),
  timerResetBtn: document.getElementById('timerResetBtn'),
  muteTimerBtn: document.getElementById('muteTimerBtn'),
  currentReaderLabel: document.getElementById('currentReaderLabel'),
  nextReaderBtn: document.getElementById('nextReaderBtn'),
  readersInput: document.getElementById('readersInput'),
  notesCountBadge: document.getElementById('notesCountBadge'),
  noteKindQuestionBtn: document.getElementById('noteKindQuestionBtn'),
  noteKindInsightBtn: document.getElementById('noteKindInsightBtn'),
  noteQuickInput: document.getElementById('noteQuickInput'),
  noteAddBtn: document.getElementById('noteAddBtn'),
  notesEmptyState: document.getElementById('notesEmptyState'),
  notesList: document.getElementById('notesList'),
  openWrapUpBtn: document.getElementById('openWrapUpBtn'),
  wrapUpModal: document.getElementById('wrapUpModal'),
  wrapUpCloseBtn: document.getElementById('wrapUpCloseBtn'),
  wrapUpChapterInput: document.getElementById('wrapUpChapterInput'),
  wrapUpPagesInput: document.getElementById('wrapUpPagesInput'),
  wrapUpIncludeCards: document.getElementById('wrapUpIncludeCards'),
  wrapUpIncludeCloze: document.getElementById('wrapUpIncludeCloze'),
  wrapUpSaveBookmark: document.getElementById('wrapUpSaveBookmark'),
  wrapUpRunBtn: document.getElementById('wrapUpRunBtn'),
  wrapUpResultsBox: document.getElementById('wrapUpResultsBox'),
  wrapUpSummaryGrid: document.getElementById('wrapUpSummaryGrid'),
  wrapUpRecapTextarea: document.getElementById('wrapUpRecapTextarea'),
  wrapUpCopyBtn: document.getElementById('wrapUpCopyBtn'),
  wrapUpDownloadPdfBtn: document.getElementById('wrapUpDownloadPdfBtn'),
  wrapUpDownloadCsvBtn: document.getElementById('wrapUpDownloadCsvBtn'),
  capturePopover: document.getElementById('capturePopover'),
  popTerm: document.getElementById('popTerm'),
  popPos: document.getElementById('popPos'),
  popIpa: document.getElementById('popIpa'),
  popListenBtn: document.getElementById('popListenBtn'),
  popSlowBtn: document.getElementById('popSlowBtn'),
  popCloseBtn: document.getElementById('popCloseBtn'),
  popMeaning: document.getElementById('popMeaning'),
  popTechBox: document.getElementById('popTechBox'),
  popTechMeaning: document.getElementById('popTechMeaning'),
  popArabic: document.getElementById('popArabic'),
  popNoteInput: document.getElementById('popNoteInput'),
  popCaptureBtn: document.getElementById('popCaptureBtn'),
  popCaptureLabel: document.getElementById('popCaptureLabel'),
  popDeleteBtn: document.getElementById('popDeleteBtn'),
  wordHintTooltip: document.getElementById('wordHintTooltip'),
  whBadge: document.getElementById('whBadge'),
  whTerm: document.getElementById('whTerm'),
  whIpa: document.getElementById('whIpa'),
  whGuide: document.getElementById('whGuide'),
  whListenBtn: document.getElementById('whListenBtn'),
  whSlowBtn: document.getElementById('whSlowBtn'),
  whCloseBtn: document.getElementById('whCloseBtn'),
  whTip: document.getElementById('whTip'),
  whTechBox: document.getElementById('whTechBox'),
  whTechMeaning: document.getElementById('whTechMeaning'),
  whConfusionBox: document.getElementById('whConfusionBox'),
  whConfusion: document.getElementById('whConfusion'),
  whArabic: document.getElementById('whArabic'),
  toast: document.getElementById('toast'),
};

const appState = {
  tracks: [],
  activeTrack: null,
  sessionId: '02-chapter-2',
  page: 1,
  scale: 1.25,
  uiScale: 1.0,
  pdfTheme: 'dark',
  captures: [],
  allCards: [],
  readingHints: [],
  hintsVisible: true,
  hintLevel: 'b1',
  autoHoverCoach: false,
  notes: [],
  activeNoteKind: 'question',
  privateBookmarks: {},
  activeResumeBookmark: null,
  filteredCards: [],
  cardIndex: 0,
  cardFlipped: false,
  activeSidebarTab: 'words',
  spotlightOn: false,
  spotlightPlaying: false,
  spotlightSpeed: 2,
  spotlightAutoSkip: true,
  spotlightFollowMouse: false,
  spotlightY: 220,
  readers: [],
  activeReaderIdx: 0,
  popoverPayload: null,
};

let activeAudio = null;
let cachedVoices = [];
let spotlightTimer = null;
let spotlightLastTs = null;
let spotlightScrollCarry = 0;

// 7 speed levels in pixels per second (calibrated from A1 gentle read-aloud up to fast scanning)
const SPOTLIGHT_SPEEDS = {
  1: { pxPerSec: 3.5, label: 'A1 Gentle' },
  2: { pxPerSec: 6.5, label: 'A2 Easy' },
  3: { pxPerSec: 10.5, label: 'B1 Slow' },
  4: { pxPerSec: 16.5, label: 'B2 Steady' },
  5: { pxPerSec: 25, label: 'C1 Smooth' },
  6: { pxPerSec: 38, label: 'Brisk' },
  7: { pxPerSec: 56, label: 'Fast' },
};
let timerDuration = 600;
let timerRemaining = 600;
let timerInterval = null;
let timerRunning = false;
let timerMuted = false;
let stateSaveTimer = null;
let toastTimer = null;

const viewer = new PdfViewer({
  stageEl: el.pdfStage,
  pagesContainerEl: el.pdfPagesContainer,
  onVisiblePageChange: (pageNum) => {
    appState.page = pageNum;
    syncPageIndicators(pageNum);
    scheduleStateSave();
  },
  onHighlightClick: (item, rect) => openExistingCapturePopover(item, rect),
  onCardAnchorClick: (card) => openCardInSidebar(card, false),
  onHintClick: (hint) => handleHintClick(hint),
  onWordHintHover: (hint, anchorRect, meta) => handleWordHintHover(hint, anchorRect, meta),
  onWordHintLeave: () => scheduleHideWordHintTooltip(),
  onWordHintSpeak: (word) => pronounce(word),
  onPdfLinkClick: ({ targetPage, fromPage }) => {
    hideWordHintTooltip();
    closePopover();
    goToPage(targetPage, 'auto');
    showToast(`↪ Jumped to p.${targetPage} (from p.${fromPage})`);
  },
});

let wordHintHideTimer = null;
let wordHintSwitchTimer = null;
let activeWordHintTerm = '';
let activeWordHintKey = '';
let wordHintPinned = false;
let lastPointerPos = { x: -1, y: -1 };

function formatStressGuideHtml(guide) {
  return escapeHtml(guide).replace(/\b([A-Z]{2,})\b/g, '<span class="px-1 rounded bg-amber-500/20 text-amber-300 underline decoration-amber-400/70">$1</span>');
}

function handleWordHintHover(hint, anchorRect, meta = {}) {
  if (!el.capturePopover.classList.contains('hidden')) return;
  const nextKey = meta.key || hint.word;
  const isVisible = !el.wordHintTooltip.classList.contains('hidden');

  if (isVisible && nextKey === activeWordHintKey) {
    clearTimeout(wordHintHideTimer);
    clearTimeout(wordHintSwitchTimer);
    return;
  }

  clearTimeout(wordHintSwitchTimer);
  if (isVisible) {
    // Grace delay when switching to another word so moving the cursor across a nearby
    // word toward the open tooltip never hijacks it.
    wordHintSwitchTimer = setTimeout(() => {
      if (!el.wordHintTooltip.matches(':hover')) {
        showWordHintTooltip(hint, anchorRect, meta);
      }
    }, 280);
  } else {
    showWordHintTooltip(hint, anchorRect, meta);
  }
}

function showWordHintTooltip(hint, anchorRect, meta = {}) {
  if (!el.capturePopover.classList.contains('hidden')) return;
  clearTimeout(wordHintHideTimer);
  clearTimeout(wordHintSwitchTimer);
  activeWordHintTerm = hint.word;
  activeWordHintKey = meta.key || hint.word;
  wordHintPinned = Boolean(meta.pinned);

  // Badge for Idiom or Cross-Chapter Seen-Before Recall
  if (hint.kind === 'idiom') {
    el.whBadge.textContent = '✨ English Idiom / Phrase';
    el.whBadge.className = 'inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-mono font-bold bg-purple-500/20 text-purple-300 border border-purple-400/40';
  } else if (hint.kind === 'seen' && hint.seenMeta) {
    el.whBadge.textContent = `↻ ${hint.seenMeta}`;
    el.whBadge.className = 'inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[10px] font-mono font-bold bg-emerald-500/20 text-emerald-300 border border-emerald-400/40';
  } else {
    el.whBadge.className = 'hidden';
  }

  el.whTerm.textContent = hint.word;
  if (hint.ipa) {
    el.whIpa.textContent = hint.ipa;
    el.whIpa.classList.remove('hidden');
  } else {
    el.whIpa.classList.add('hidden');
  }
  el.whGuide.innerHTML = hint.kind === 'idiom' ? '' : formatStressGuideHtml(hint.guide || '');
  el.whGuide.classList.toggle('hidden', hint.kind === 'idiom' || !hint.guide);
  el.whTip.textContent = hint.tip || '';

  if (hint.techMeaning) {
    el.whTechMeaning.textContent = hint.techMeaning;
    el.whTechBox.classList.remove('hidden');
  } else {
    el.whTechBox.classList.add('hidden');
  }

  if (hint.confusionTip) {
    el.whConfusion.textContent = hint.confusionTip;
    el.whConfusionBox.classList.remove('hidden');
  } else {
    el.whConfusionBox.classList.add('hidden');
  }

  if (hint.arabicHint) {
    el.whArabic.textContent = hint.arabicHint;
    el.whArabic.classList.remove('hidden');
  } else {
    el.whArabic.classList.add('hidden');
  }

  const tip = el.wordHintTooltip;
  tip.classList.remove('hidden');
  tip.style.maxHeight = '';
  tip.style.overflowY = '';
  tip.style.transformOrigin = 'top left';
  tip.style.transform = `scale(${appState.uiScale})`;
  const tipRect = tip.getBoundingClientRect();
  if (appState.spotlightOn) {
    const pos = computeSpotlightSafePosition(tip, tipRect.width, tipRect.height);
    tip.style.left = `${Math.round(pos.left)}px`;
    tip.style.top = `${Math.round(pos.top)}px`;
    return;
  }
  const margin = 10;
  let left = anchorRect.left + anchorRect.width / 2 - tipRect.width / 2;
  left = Math.max(margin, Math.min(window.innerWidth - tipRect.width - margin, left));

  // If another hinted word sits right above this one, place the tooltip BELOW so moving
  // the mouse into the tooltip never crosses the upper word!
  const canPlaceBelow = anchorRect.bottom + 8 + tipRect.height <= window.innerHeight - margin;
  const canPlaceAbove = anchorRect.top - tipRect.height - 8 >= 56;
  let top;
  if (meta.hasHintAbove && canPlaceBelow) {
    top = anchorRect.bottom + 6;
  } else if (canPlaceAbove) {
    top = anchorRect.top - tipRect.height - 6;
  } else {
    top = Math.min(window.innerHeight - tipRect.height - margin, anchorRect.bottom + 6);
  }
  tip.style.left = `${Math.round(left)}px`;
  tip.style.top = `${Math.round(top)}px`;
}

function hideWordHintTooltip() {
  clearTimeout(wordHintHideTimer);
  clearTimeout(wordHintSwitchTimer);
  el.wordHintTooltip.classList.add('hidden');
  activeWordHintTerm = '';
  activeWordHintKey = '';
  wordHintPinned = false;
}

function scheduleHideWordHintTooltip() {
  if (wordHintPinned) return;
  clearTimeout(wordHintSwitchTimer);
  clearTimeout(wordHintHideTimer);
  wordHintHideTimer = setTimeout(() => {
    if (!el.wordHintTooltip.matches(':hover')) {
      el.wordHintTooltip.classList.add('hidden');
      activeWordHintKey = '';
    }
  }, 300);
}

function setAutoHoverCoach(enabled, announce = true) {
  appState.autoHoverCoach = Boolean(enabled);
  viewer.setAutoHoverCoach(appState.autoHoverCoach);
  if (appState.autoHoverCoach) {
    el.coachModeLabel.textContent = 'Hover';
    el.coachModeBtn.className = 'inline-flex items-center gap-1 px-2 py-1.5 rounded-lg bg-teal-500/15 border border-jb-teal text-jb-teal text-xs font-semibold transition';
  } else {
    el.coachModeLabel.textContent = 'Coach';
    el.coachModeBtn.className = 'inline-flex items-center gap-1 px-2 py-1.5 rounded-lg bg-jb-elevated border border-amber-500/45 text-jb-amber text-xs font-semibold transition';
    hideWordHintTooltip();
  }
  scheduleStateSave();
  if (announce) {
    showToast(
      appState.autoHoverCoach
        ? 'Reading Coach: Auto-Hover ON (or press E on any word)'
        : 'Reading Coach: Key E Mode — point at any word & press E'
    );
  }
}

function peekWordUnderMouse() {
  if (lastPointerPos.x < 0 || lastPointerPos.y < 0) {
    showToast('Point your mouse over any word and press E');
    return;
  }
  const found = viewer.getWordHintAtPoint(lastPointerPos.x, lastPointerPos.y);
  if (!found) {
    if (!el.wordHintTooltip.classList.contains('hidden')) {
      hideWordHintTooltip();
    } else {
      showToast('Move mouse over a word on the page & press E');
    }
    return;
  }
  const isVisible = !el.wordHintTooltip.classList.contains('hidden');
  if (isVisible && found.meta.key === activeWordHintKey) {
    hideWordHintTooltip();
    return;
  }
  showWordHintTooltip(found.hit, found.anchorRect, found.meta);
}

function showToast(msg) {
  el.toast.textContent = msg;
  el.toast.classList.remove('opacity-0');
  el.toast.classList.add('opacity-100');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    el.toast.classList.remove('opacity-100');
    el.toast.classList.add('opacity-0');
  }, 2200);
}

function escapeHtml(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function sanitizeSessionId(raw) {
  const cleaned = String(raw || '')
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9-]+/g, '-')
    .replace(/^-+|-+$/g, '');
  return cleaned || '01-session';
}

async function apiJson(url, options = {}) {
  const resp = await fetch(url, {
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) },
    ...options,
  });
  const data = await resp.json();
  if (!resp.ok) {
    throw new Error(data.error || `Request failed (${resp.status})`);
  }
  return data;
}

function scheduleStateSave() {
  clearTimeout(stateSaveTimer);
  stateSaveTimer = setTimeout(() => {
    if (!appState.activeTrack) return;
    apiJson('/api/state', {
      method: 'POST',
      body: JSON.stringify({
        book: appState.activeTrack.slug,
        session: appState.sessionId,
        page: appState.page,
        zoom: appState.scale,
        uiScale: appState.uiScale,
        pdfTheme: appState.pdfTheme,
        spotlightSpeed: appState.spotlightSpeed,
        hintLevel: appState.hintLevel,
        autoHoverCoach: appState.autoHoverCoach,
        readers: appState.readers,
        activeReaderIdx: appState.activeReaderIdx,
      }),
    }).catch(() => {});
  }, 400);
}

// =========================================================================
// GOOGLE VOICE PRONUNCIATION (/api/tts -> Google browser voice fallback)
// =========================================================================
function refreshVoices() {
  if ('speechSynthesis' in window) {
    cachedVoices = window.speechSynthesis.getVoices() || [];
  }
}
if ('speechSynthesis' in window) {
  refreshVoices();
  window.speechSynthesis.onvoiceschanged = refreshVoices;
}

function pickGoogleEnglishVoice() {
  if (!cachedVoices.length) refreshVoices();
  return (
    cachedVoices.find((v) => /google us english/i.test(v.name)) ||
    cachedVoices.find((v) => /google.*english/i.test(v.name)) ||
    cachedVoices.find((v) => /^en-US$/i.test(v.lang)) ||
    cachedVoices.find((v) => /^en/i.test(v.lang)) ||
    null
  );
}

function speakGoogleBrowserFallback(term, rate = 1.0) {
  if (!('speechSynthesis' in window)) {
    showToast('Speech synthesis unavailable in this browser');
    return;
  }
  window.speechSynthesis.cancel();
  const utt = new SpeechSynthesisUtterance(term);
  const voice = pickGoogleEnglishVoice();
  if (voice) utt.voice = voice;
  utt.lang = voice ? voice.lang : 'en-US';
  utt.rate = rate < 1 ? Math.max(0.55, rate * 0.9) : 0.94;
  window.speechSynthesis.speak(utt);
}

function pronounce(term, rate = 1.0) {
  const cleaned = String(term || '').trim();
  if (!cleaned) return;
  if (activeAudio) {
    try { activeAudio.pause(); } catch (_) {}
    activeAudio = null;
  }
  const url = `/api/tts?word=${encodeURIComponent(cleaned)}&lang=en`;
  const audio = new Audio(url);
  audio.playbackRate = rate;
  if ('preservesPitch' in audio) audio.preservesPitch = true;
  if ('webkitPreservesPitch' in audio) audio.webkitPreservesPitch = true;
  activeAudio = audio;
  audio.play().catch(() => {
    speakGoogleBrowserFallback(cleaned, rate);
  });
}

// =========================================================================
// PDF THEME & SPOTLIGHT
// =========================================================================
function applyPdfTheme(theme) {
  appState.pdfTheme = theme;
  el.pdfPagesContainer.classList.remove('pdf-theme-paper', 'pdf-theme-sepia', 'pdf-theme-dark');
  el.pdfPagesContainer.classList.add(`pdf-theme-${theme}`);
  document.querySelectorAll('.pdf-theme-btn').forEach((btn) => {
    if (btn.dataset.pdfTheme === theme) {
      btn.className = 'pdf-theme-btn px-2 py-1 rounded-md font-semibold bg-jb-amber text-[#16171a] transition';
    } else {
      btn.className = 'pdf-theme-btn px-2 py-1 rounded-md font-medium text-jb-muted hover:text-jb-bright transition';
    }
  });
  scheduleStateSave();
}

function computeSpotlightSafePosition(boxEl, boxW, boxH) {
  const margin = 10;
  const sidebarEl = document.getElementById('sessionSidebar');
  const sidebarVisible =
    sidebarEl &&
    !document.body.classList.contains('zen-mode') &&
    !document.body.classList.contains('sidebar-collapsed') &&
    sidebarEl.getBoundingClientRect().width > 160;

  if (sidebarVisible) {
    const sb = sidebarEl.getBoundingClientRect();
    // Dock cleanly inside the right sidebar column so 100% of the PDF & Spotlight stay completely unobstructed!
    const left = Math.max(margin, Math.min(window.innerWidth - boxW - margin, sb.left + (sb.width - boxW) / 2));
    const top = Math.max(margin, sb.top + 8);
    const maxUnscaledH = Math.max(220, Math.floor((window.innerHeight - top - margin) / Math.max(0.5, appState.uiScale)));
    if (boxEl) {
      boxEl.style.maxHeight = `${maxUnscaledH}px`;
      boxEl.style.overflowY = 'auto';
    }
    return { left, top };
  }

  // Fallback when sidebar is hidden (Zen Mode): dock in dimmed area strictly outside #spotlightBand & #spotlightHud
  const stageRect = el.pdfStage.getBoundingClientRect();
  const bandRect = el.spotlightBand.getBoundingClientRect();
  const hudRect = !el.spotlightHud.classList.contains('hidden')
    ? el.spotlightHud.getBoundingClientRect()
    : { top: window.innerHeight - 12 };
  const headerRect = document.querySelector('header')?.getBoundingClientRect() || { bottom: 64 };

  const preferredLeft = stageRect.right - boxW - 14;
  const left = Math.max(margin, Math.min(window.innerWidth - boxW - margin, preferredLeft));
  const minTop = Math.max(margin, headerRect.bottom + 10);
  const maxBottom = Math.min(window.innerHeight - margin, hudRect.top - 10);
  const belowTop = bandRect.bottom + 14;
  const availBelow = maxBottom - belowTop;
  const aboveBottom = bandRect.top - 14;
  const availAbove = aboveBottom - minTop;

  let top;
  let availH;
  if (availBelow >= boxH || availBelow >= availAbove) {
    top = belowTop;
    availH = Math.max(160, availBelow);
  } else {
    availH = Math.max(160, availAbove);
    top = Math.max(minTop, aboveBottom - Math.min(boxH, availH));
  }
  if (boxEl) {
    boxEl.style.maxHeight = `${Math.floor(availH / Math.max(0.5, appState.uiScale))}px`;
    boxEl.style.overflowY = 'auto';
  }
  return { left, top };
}

function keepFloatingDialogsClearOfSpotlight() {
  if (!appState.spotlightOn) return;
  for (const box of [el.capturePopover, el.wordHintTooltip]) {
    if (!box || box.classList.contains('hidden')) continue;
    const rect = box.getBoundingClientRect();
    const pos = computeSpotlightSafePosition(box, rect.width, rect.height);
    box.style.left = `${Math.round(pos.left)}px`;
    box.style.top = `${Math.round(pos.top)}px`;
  }
}

function updateSpotlightPosition(centerY) {
  const bandHeight = 92;
  const clampedY = Math.max(88, Math.min(window.innerHeight - 96, centerY));
  appState.spotlightY = clampedY;
  const top = Math.max(0, clampedY - bandHeight / 2);
  el.spotlightTopMask.style.height = `${top}px`;
  el.spotlightBand.style.top = `${top}px`;
  el.spotlightBand.style.height = `${bandHeight}px`;
  el.spotlightBottomMask.style.top = `${top + bandHeight}px`;
  keepFloatingDialogsClearOfSpotlight();
}

function updateSpotlightHudUI() {
  el.spotlightOverlay.classList.toggle('hidden', !appState.spotlightOn);
  el.spotlightHud.classList.toggle('hidden', !appState.spotlightOn);
  el.spotlightBtn.classList.toggle('border-jb-amber', appState.spotlightOn);
  el.spotlightBtn.classList.toggle('text-jb-amber', appState.spotlightOn);
  el.spotlightBand.classList.toggle('is-playing', appState.spotlightPlaying);

  if (appState.spotlightPlaying) {
    el.spotlightPlayPauseLabel.textContent = '⏸ Pause';
    el.spotlightPlayPauseBtn.className = 'inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg bg-amber-500 hover:bg-amber-400 text-[#16171a] font-bold transition';
  } else {
    el.spotlightPlayPauseLabel.textContent = '▶ Auto';
    el.spotlightPlayPauseBtn.className = 'inline-flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg bg-teal-600 hover:bg-teal-500 text-white font-bold transition';
  }

  document.querySelectorAll('.spot-speed-btn').forEach((btn) => {
    const active = Number(btn.dataset.spotSpeed) === appState.spotlightSpeed;
    btn.className = active
      ? 'spot-speed-btn px-1.5 py-0.5 rounded font-mono font-bold bg-jb-amber text-[#16171a] transition'
      : 'spot-speed-btn px-1.5 py-0.5 rounded font-mono font-bold text-jb-muted hover:text-jb-bright transition';
  });
  const activeCfg = SPOTLIGHT_SPEEDS[appState.spotlightSpeed] || SPOTLIGHT_SPEEDS[2];
  el.spotlightSpeedLabel.textContent = activeCfg.label;

  el.spotlightAutoSkipBtn.classList.toggle('border-jb-teal', appState.spotlightAutoSkip);
  el.spotlightAutoSkipBtn.classList.toggle('text-jb-teal', appState.spotlightAutoSkip);
  el.spotlightAutoSkipBtn.classList.toggle('border-jb-border', !appState.spotlightAutoSkip);
  el.spotlightAutoSkipBtn.classList.toggle('text-jb-muted', !appState.spotlightAutoSkip);

  el.spotlightMouseBtn.classList.toggle('border-jb-teal', appState.spotlightFollowMouse);
  el.spotlightMouseBtn.classList.toggle('text-jb-teal', appState.spotlightFollowMouse);
}

function getNearbyRenderedTextRects() {
  const rects = [];
  const slots = el.pdfPagesContainer.querySelectorAll('.pdf-page-slot.is-rendered');
  for (const slot of slots) {
    const sr = slot.getBoundingClientRect();
    if (sr.bottom < -120 || sr.top > window.innerHeight + 1400) continue;
    const spans = slot.querySelectorAll('.textLayer span');
    for (const sp of spans) {
      if (!sp.textContent || !sp.textContent.trim()) continue;
      const r = sp.getBoundingClientRect();
      if (r.height > 2 && r.width > 1) {
        rects.push({ top: r.top, bottom: r.bottom });
      }
    }
  }
  return rects;
}

function hasTextNearSpotlightBand() {
  const bandHalf = 46;
  const bandTop = appState.spotlightY - bandHalf - 10;
  const bandBottom = appState.spotlightY + bandHalf + 10;
  const rects = getNearbyRenderedTextRects();
  if (!rects.length) return true; // Don't race ahead while page text layer is still loading
  return rects.some((r) => r.bottom >= bandTop && r.top <= bandBottom);
}

async function skipSpotlightWhitespace() {
  if (!appState.spotlightOn) return;
  const bandHalf = 46;
  const searchAfterY = appState.spotlightY + bandHalf - 4;
  const rects = getNearbyRenderedTextRects();

  // Find the closest text line strictly below the current reading band
  let nextTop = Infinity;
  for (const r of rects) {
    if (r.top > searchAfterY && r.top < nextTop) {
      nextTop = r.top;
    }
  }

  const stage = el.pdfStage;
  const maxScroll = Math.max(0, stage.scrollHeight - stage.clientHeight);
  const comfortY = Math.round(window.innerHeight * 0.34);

  if (nextTop < Infinity) {
    if (nextTop + 20 <= window.innerHeight - 110) {
      updateSpotlightPosition(nextTop + 20);
    } else {
      const scrollNeeded = (nextTop + 20) - comfortY;
      stage.scrollTop = Math.min(maxScroll, Math.max(0, stage.scrollTop + scrollNeeded));
      updateSpotlightPosition(comfortY);
    }
    return;
  }

  // Fallback: jump cleanly to the next page and align onto its first text line
  if (viewer.numPages && appState.page < viewer.numPages) {
    const targetPage = appState.page + 1;
    goToPage(targetPage, 'auto');
    await viewer.renderPage(targetPage);
    const nextSlot = el.pdfPagesContainer.querySelector(`.pdf-page-slot[data-page="${targetPage}"]`);
    if (nextSlot) {
      let firstTop = Infinity;
      for (const sp of nextSlot.querySelectorAll('.textLayer span')) {
        if (!sp.textContent || !sp.textContent.trim()) continue;
        const r = sp.getBoundingClientRect();
        if (r.height > 2 && r.top < firstTop) firstTop = r.top;
      }
      if (firstTop < Infinity) {
        const scrollNeeded = (firstTop + 20) - comfortY;
        stage.scrollTop = Math.min(maxScroll, Math.max(0, stage.scrollTop + scrollNeeded));
        updateSpotlightPosition(comfortY);
      } else {
        updateSpotlightPosition(comfortY);
      }
    }
  }
}

function stopSpotlightAuto(silent = false) {
  if (!appState.spotlightPlaying) return;
  appState.spotlightPlaying = false;
  if (spotlightTimer) {
    clearInterval(spotlightTimer);
    spotlightTimer = null;
  }
  spotlightLastTs = null;
  spotlightScrollCarry = 0;
  updateSpotlightHudUI();
  if (!silent) showToast('Spotlight paused — select any word freely (Space to resume)');
}

function stepSpotlightAuto() {
  if (!appState.spotlightOn || !appState.spotlightPlaying) return;
  const now = performance.now();
  if (spotlightLastTs === null) {
    spotlightLastTs = now;
    return;
  }
  const dt = Math.min(0.15, (now - spotlightLastTs) / 1000);
  spotlightLastTs = now;

  const speedCfg = SPOTLIGHT_SPEEDS[appState.spotlightSpeed] || SPOTLIGHT_SPEEDS[2];
  const inWhitespace = appState.spotlightAutoSkip && !hasTextNearSpotlightBand();
  const effectivePxPerSec = inWhitespace ? Math.max(260, speedCfg.pxPerSec * 4) : speedCfg.pxPerSec;
  const deltaPx = effectivePxPerSec * dt;
  const stage = el.pdfStage;
  const scrollZoneY = Math.round(window.innerHeight * 0.58);
  const maxScroll = Math.max(0, stage.scrollHeight - stage.clientHeight);

  if (appState.spotlightY < scrollZoneY || stage.scrollTop >= maxScroll - 2) {
    const nextY = appState.spotlightY + deltaPx;
    if (nextY >= window.innerHeight - 96 && stage.scrollTop >= maxScroll - 2) {
      updateSpotlightPosition(window.innerHeight - 96);
      stopSpotlightAuto(true);
      showToast('Reached end of book');
      return;
    }
    updateSpotlightPosition(nextY);
  } else {
    spotlightScrollCarry += deltaPx;
    const wholePx = Math.floor(spotlightScrollCarry);
    if (wholePx >= 1) {
      stage.scrollTop = Math.min(maxScroll, stage.scrollTop + wholePx);
      spotlightScrollCarry -= wholePx;
    }
  }
}

function startSpotlightAuto() {
  if (!appState.spotlightOn) {
    appState.spotlightOn = true;
    updateSpotlightPosition(appState.spotlightY);
  }
  if (appState.spotlightPlaying) return;
  appState.spotlightPlaying = true;
  appState.spotlightFollowMouse = false;
  spotlightLastTs = performance.now();
  spotlightScrollCarry = 0;
  updateSpotlightHudUI();
  spotlightTimer = setInterval(stepSpotlightAuto, 25);
  const cfg = SPOTLIGHT_SPEEDS[appState.spotlightSpeed] || SPOTLIGHT_SPEEDS[2];
  showToast(`Spotlight auto-moving · Speed ${appState.spotlightSpeed} (${cfg.label})`);
}

function toggleSpotlightAuto() {
  if (appState.spotlightPlaying) stopSpotlightAuto();
  else startSpotlightAuto();
}

function setSpotlightSpeed(level) {
  const clamped = Math.max(1, Math.min(7, Number(level) || 2));
  appState.spotlightSpeed = clamped;
  updateSpotlightHudUI();
  scheduleStateSave();
  const cfg = SPOTLIGHT_SPEEDS[clamped];
  showToast(`Spotlight Speed ${clamped} (${cfg.label})`);
}

function toggleSpotlight() {
  appState.spotlightOn = !appState.spotlightOn;
  if (!appState.spotlightOn) {
    stopSpotlightAuto(true);
    updateSpotlightHudUI();
    showToast('Spotlight OFF');
    return;
  }
  updateSpotlightPosition(appState.spotlightY);
  updateSpotlightHudUI();
  showToast('Spotlight ON — press Space to auto-move, or Shift+↑/↓');
}

// =========================================================================
// BOOK, CHAPTER, SCROLL PAGE SYNC & ATTACHED DECK LINKS
// =========================================================================
function inferChapterForPage(track, page) {
  const chapters = track?.chapters || [];
  for (const ch of chapters) {
    if (ch.startPage && ch.endPage && page >= ch.startPage && page <= ch.endPage) {
      return ch.number;
    }
  }
  return track?.currentChapter || 1;
}

function defaultSessionForTrack(track) {
  const chNum = track.currentChapter || 1;
  return `${String(chNum).padStart(2, '0')}-chapter-${chNum}`;
}

function updateAttachedSiteLinks(slug) {
  const deckHref = `/site/tracks/${encodeURIComponent(slug)}/deck.html`;
  const vocabHref = `/site/tracks/${encodeURIComponent(slug)}/vocab.html`;
  const mapHref = `/site/tracks/${encodeURIComponent(slug)}/map.html`;
  el.headerFullDeckLink.href = deckHref;
  el.sidebarFullDeckLink.href = deckHref;
  el.sidebarVocabLink.href = vocabHref;
  el.sidebarMapLink.href = mapHref;
}

function syncPageIndicators(pageNum) {
  el.pageInput.value = String(pageNum);
  el.zoomInput.value = String(Math.round(appState.scale * 100));
  if (!appState.activeTrack) return;

  const chNum = inferChapterForPage(appState.activeTrack, pageNum);
  const chObj = (appState.activeTrack.chapters || []).find((c) => c.number === chNum);
  if (chObj && chObj.startPage) {
    el.chapterSelect.value = String(chObj.startPage);
  }
  const prevLabel = el.cardsChapterFilterLabel.textContent;
  const nextLabel = `Chapter ${chNum} only`;
  if (prevLabel !== nextLabel) {
    el.cardsChapterFilterLabel.textContent = nextLabel;
    refreshMiniCards();
  }
}

async function selectTrack(slug, savedState = {}) {
  const track = appState.tracks.find((t) => t.slug === slug) || appState.tracks[0];
  if (!track) return;
  appState.activeTrack = track;
  el.bookSelect.value = track.slug;
  updateAttachedSiteLinks(track.slug);

  const chapters = track.chapters || [];
  el.chapterSelect.innerHTML = chapters.length
    ? chapters.map((c) => `<option value="${c.startPage || 1}">Ch ${c.number}: ${escapeHtml(c.title)} (p.${c.startPage || '?'})</option>`).join('')
    : '<option value="1">Chapter 1</option>';

  const suggested = defaultSessionForTrack(track);
  const allSessions = [...new Set([...(track.sessions || []), suggested])];
  el.sessionDatalist.innerHTML = allSessions.map((s) => `<option value="${escapeHtml(s)}"></option>`).join('');

  const sameBookSaved = savedState.book === track.slug;
  appState.sessionId = sanitizeSessionId(sameBookSaved && savedState.session ? savedState.session : suggested);
  el.sessionInput.value = appState.sessionId;
  el.sessionInput.style.width = `${Math.max(14, appState.sessionId.length + 3)}ch`;

  const currentChObj = chapters.find((c) => c.number === track.currentChapter);
  const initialPage = sameBookSaved && savedState.page ? Number(savedState.page) : (currentChObj?.startPage || 1);
  appState.page = Math.max(1, initialPage);
  appState.scale = sameBookSaved && savedState.zoom ? Number(savedState.zoom) : appState.scale;

  await Promise.all([loadSessionCaptures(), loadSessionNotes(), loadAllTrackCaptures(), loadTrackCards(), loadTrackHints(), loadTrackGlossary()]);
  refreshResumeBookmarkBanner();

  if (!track.pdfAvailable) {
    el.pdfPagesContainer.classList.add('hidden');
    el.pdfLoadingBanner.classList.add('hidden');
    el.missingPdfBanner.classList.remove('hidden');
    el.missingPdfText.textContent = `Expected local PDF at "${track.localPdf || `books/${track.slug}.pdf`}". Place the PDF inside books/ and refresh.`;
    el.pageCountLabel.textContent = '0';
    return;
  }

  el.missingPdfBanner.classList.add('hidden');
  el.pdfPagesContainer.classList.add('hidden');
  el.pdfLoadingBanner.classList.remove('hidden');

  try {
    el.pdfPagesContainer.classList.remove('hidden');
    const numPages = await viewer.loadDocument(
      `/api/tracks/${encodeURIComponent(track.slug)}/pdf`,
      appState.scale,
      appState.page
    );
    el.pageCountLabel.textContent = String(numPages);
    appState.page = Math.min(appState.page, numPages);
    el.pdfLoadingBanner.classList.add('hidden');
    viewer.setCaptures(appState.captures);
    viewer.setCardsAndHints(appState.allCards, appState.readingHints, currentMiniCardId());
    syncPageIndicators(appState.page);
  } catch (err) {
    el.pdfLoadingBanner.classList.add('hidden');
    el.pdfPagesContainer.classList.add('hidden');
    el.missingPdfBanner.classList.remove('hidden');
    el.missingPdfText.textContent = `Could not render PDF: ${err.message}`;
  }
}

function goToPage(pageNum, behavior = 'smooth') {
  if (!viewer.numPages) return;
  const clamped = Math.max(1, Math.min(viewer.numPages, pageNum));
  const effectiveBehavior = Math.abs(clamped - appState.page) > 3 ? 'auto' : behavior;
  closePopover();
  appState.page = clamped;
  viewer.scrollToPage(clamped, effectiveBehavior);
  syncPageIndicators(clamped);
  scheduleStateSave();
}

async function applyZoom(nextScale, announce = false) {
  if (!viewer.numPages) return;
  appState.scale = Math.max(0.75, Math.min(2.5, Number(nextScale.toFixed(2))));
  const pct = Math.round(appState.scale * 100);
  el.zoomInput.value = String(pct);
  await viewer.setScale(appState.scale);
  scheduleStateSave();
  if (announce) showToast(`PDF Zoom: ${pct}%`);
}

function applyUiZoom(nextUiScale, announce = false) {
  const clamped = Math.max(0.5, Math.min(1.3, Number(Number(nextUiScale).toFixed(2)) || 1.0));
  appState.uiScale = clamped;
  document.documentElement.style.fontSize = '16px';
  document.documentElement.style.setProperty('--ui-scale', String(clamped));
  const zoomStr = String(clamped);
  const headerEl = document.querySelector('header');
  const sidebarEl = document.getElementById('sessionSidebar');
  for (const target of [headerEl, el.resumeBookmarkBanner, sidebarEl, el.spotlightHud, el.wrapUpModal, el.toast]) {
    if (target) target.style.zoom = zoomStr;
  }
  for (const floating of [el.capturePopover, el.wordHintTooltip]) {
    if (floating) {
      floating.style.transformOrigin = 'top left';
      floating.style.transform = `scale(${clamped})`;
    }
  }
  const pct = Math.round(clamped * 100);
  el.uiZoomResetBtn.textContent = `${pct}%`;
  scheduleStateSave();
  if (announce) showToast(`App UI Zoom: ${pct}%`);
}

async function loadSessionCaptures() {
  if (!appState.activeTrack) return;
  el.capturesFileHint.textContent = `sessions/${appState.sessionId}/captures.json`;
  const data = await apiJson(
    `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/sessions/${encodeURIComponent(appState.sessionId)}/captures`
  );
  appState.captures = data.captures || [];
  renderWordsList();
  viewer.setCaptures(appState.captures);
}

async function loadTrackCards() {
  if (!appState.activeTrack) return;
  const data = await apiJson(`/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/cards`);
  appState.allCards = data.cards || [];
  refreshMiniCards();
  viewer.setCardsAndHints(appState.allCards, appState.readingHints, currentMiniCardId());
}

async function loadTrackHints() {
  if (!appState.activeTrack) return;
  try {
    const data = await apiJson(`/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/hints`);
    appState.readingHints = data.hints || [];
  } catch (_) {
    appState.readingHints = [];
  }
  viewer.setCardsAndHints(appState.allCards, appState.readingHints, currentMiniCardId());
}

async function loadTrackGlossary() {
  if (!appState.activeTrack) return;
  try {
    const data = await apiJson(`/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/glossary`);
    viewer.setGlossary(data.entries || []);
  } catch (_) {
    viewer.setGlossary([]);
  }
}

async function loadAllTrackCaptures() {
  if (!appState.activeTrack) return;
  try {
    const data = await apiJson(`/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/captures`);
    viewer.setAllTrackCaptures(data.captures || []);
  } catch (_) {
    viewer.setAllTrackCaptures([]);
  }
}

function toggleHintsVisibility() {
  appState.hintsVisible = !appState.hintsVisible;
  document.body.classList.toggle('hints-hidden', !appState.hintsVisible);
  if (!appState.hintsVisible) hideWordHintTooltip();
  el.hintsToggleBtn.classList.toggle('border-jb-teal', appState.hintsVisible);
  el.hintsToggleBtn.classList.toggle('text-jb-teal', appState.hintsVisible);
  el.hintsToggleBtn.classList.toggle('border-jb-border', !appState.hintsVisible);
  el.hintsToggleBtn.classList.toggle('text-jb-muted', !appState.hintsVisible);
  showToast(appState.hintsVisible ? 'Word Reading Hints ON' : 'Word Reading Hints OFF');
}

function setHintLevel(level, announce = true) {
  const normalized = level === 'a1' || level === 'c1' ? level : 'b1';
  appState.hintLevel = normalized;
  if (announce && !appState.hintsVisible) {
    appState.hintsVisible = true;
    document.body.classList.remove('hints-hidden');
    el.hintsToggleBtn.classList.add('border-jb-teal', 'text-jb-teal');
    el.hintsToggleBtn.classList.remove('border-jb-border', 'text-jb-muted');
  }
  const count = viewer.setHintLevel(normalized);
  document.querySelectorAll('.hint-level-btn').forEach((btn) => {
    const active = btn.dataset.hintLevel === normalized;
    btn.className = active
      ? 'hint-level-btn px-1.5 py-1 rounded-md font-bold bg-teal-500/20 text-jb-teal transition'
      : 'hint-level-btn px-1.5 py-1 rounded-md font-bold text-jb-muted hover:text-jb-bright transition';
  });
  scheduleStateSave();
  if (announce) {
    const labels = {
      a1: `A1/A2 Assist — ${count} highlights on p.${appState.page}`,
      b1: `B1/B2 Balanced — ${count} highlights on p.${appState.page}`,
      c1: `C1 Focus (traps & idioms only) — ${count} highlights on p.${appState.page}`,
    };
    showToast(`Word Hints: ${labels[normalized]}`);
  }
}

// =========================================================================
// EXACT "WHERE WE STOPPED" BOOKMARK & RESUME BANNER
// =========================================================================
function refreshResumeBookmarkBanner() {
  if (!appState.activeTrack) {
    el.resumeBookmarkBanner.classList.add('hidden');
    return;
  }
  const slug = appState.activeTrack.slug;
  const pubBm = appState.activeTrack.lastBookmark || null;
  const privBm = (appState.privateBookmarks && appState.privateBookmarks[slug]) || null;
  const bm = pubBm || privBm;
  if (!bm || !bm.page) {
    appState.activeResumeBookmark = null;
    el.resumeBookmarkBanner.classList.add('hidden');
    return;
  }
  const merged = { ...bm, nextReader: (privBm && privBm.nextReader) || '' };
  appState.activeResumeBookmark = merged;
  const parts = [`Ch ${merged.chapter || '?'} · p.${merged.page}`];
  if (merged.snippet) parts.push(`“${merged.snippet.slice(0, 72)}${merged.snippet.length > 72 ? '…' : ''}”`);
  if (merged.nextReader) parts.push(`Next reader: ${merged.nextReader}`);
  el.resumeBookmarkText.textContent = parts.join(' — ');
  el.resumeBookmarkBanner.classList.remove('hidden');
}

async function saveCurrentBookmark() {
  if (!appState.activeTrack) return;
  const slug = appState.activeTrack.slug;
  const ch = inferChapterForPage(appState.activeTrack, appState.page);
  const ratio = viewer.getPageScrollRatio(appState.page);
  const snippet = viewer.getVisibleSnippet(appState.page);
  const nextReaderName = appState.readers.length
    ? appState.readers[appState.activeReaderIdx % appState.readers.length]
    : '';
  try {
    const res = await apiJson(`/api/tracks/${encodeURIComponent(slug)}/bookmark`, {
      method: 'POST',
      body: JSON.stringify({
        page: appState.page,
        chapter: ch,
        scrollRatio: ratio,
        snippet,
        sessionId: appState.sessionId,
        nextReader: nextReaderName,
      }),
    });
    appState.activeTrack.lastBookmark = res.bookmark;
    appState.privateBookmarks[slug] = res.bookmark;
    refreshResumeBookmarkBanner();
    showToast(`📍 Saved stop point: Ch ${ch} · p.${appState.page}`);
  } catch (err) {
    showToast(`Bookmark failed: ${err.message}`);
  }
}

// =========================================================================
// LIVE QUESTION PARKING LOT & AHA-MOMENTS (?)
// =========================================================================
function setActiveNoteKind(kind) {
  appState.activeNoteKind = kind === 'insight' ? 'insight' : 'question';
  const isQ = appState.activeNoteKind === 'question';
  el.noteKindQuestionBtn.className = isQ
    ? 'py-1.5 rounded-lg border border-amber-500/45 bg-amber-500/15 text-jb-amber transition'
    : 'py-1.5 rounded-lg border border-jb-border bg-jb-surface text-jb-muted hover:text-jb-bright transition';
  el.noteKindInsightBtn.className = !isQ
    ? 'py-1.5 rounded-lg border border-teal-500/45 bg-teal-500/15 text-jb-teal transition'
    : 'py-1.5 rounded-lg border border-jb-border bg-jb-surface text-jb-muted hover:text-jb-bright transition';
}

async function loadSessionNotes() {
  if (!appState.activeTrack) return;
  try {
    const data = await apiJson(
      `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/sessions/${encodeURIComponent(appState.sessionId)}/notes`
    );
    appState.notes = data.items || [];
  } catch (_) {
    appState.notes = [];
  }
  renderNotesList();
}

function renderNotesList() {
  const items = [...appState.notes].reverse();
  el.notesCountBadge.textContent = String(items.length);
  el.notesEmptyState.classList.toggle('hidden', items.length > 0);
  el.notesList.innerHTML = items.map((n) => {
    const isQ = n.kind === 'question';
    const badge = isQ
      ? '<span class="px-1.5 py-0.5 rounded text-[10px] font-bold bg-amber-500/15 text-jb-amber border border-amber-500/30">❓ Q</span>'
      : '<span class="px-1.5 py-0.5 rounded text-[10px] font-bold bg-teal-500/15 text-jb-teal border border-teal-500/30">💡 Aha</span>';
    return `
      <div class="rounded-xl bg-jb-surface border border-jb-border p-2.5 space-y-1.5 ${n.resolved ? 'opacity-60' : ''}">
        <div class="flex items-start justify-between gap-2">
          <div class="flex items-center gap-1.5 flex-wrap">
            ${badge}
            <button data-note-jump="${n.page}" class="font-mono text-[10px] text-jb-teal hover:underline">Ch ${n.chapter || '?'} · p.${n.page}</button>
          </div>
          <div class="flex items-center gap-1 shrink-0">
            <button data-note-toggle="${escapeHtml(n.id)}" title="Mark resolved" class="px-1.5 py-0.5 rounded bg-jb-elevated border border-jb-border hover:border-jb-green text-[10px] ${n.resolved ? 'text-jb-green border-jb-green' : 'text-jb-muted'}">✓</button>
            <button data-note-del="${escapeHtml(n.id)}" title="Delete" class="px-1.5 py-0.5 rounded bg-jb-elevated border border-jb-border hover:border-jb-rose text-[10px] text-jb-muted hover:text-jb-rose">✕</button>
          </div>
        </div>
        <p class="text-xs text-jb-bright leading-snug ${n.resolved ? 'line-through' : ''}">${escapeHtml(n.text)}</p>
      </div>
    `;
  }).join('');

  el.notesList.querySelectorAll('[data-note-jump]').forEach((btn) => {
    btn.addEventListener('click', () => goToPage(Number(btn.dataset.noteJump), 'smooth'));
  });
  el.notesList.querySelectorAll('[data-note-toggle]').forEach((btn) => {
    btn.addEventListener('click', () => toggleNoteResolved(btn.dataset.noteToggle));
  });
  el.notesList.querySelectorAll('[data-note-del]').forEach((btn) => {
    btn.addEventListener('click', () => deleteNoteById(btn.dataset.noteDel));
  });
}

async function submitQuickNote() {
  if (!appState.activeTrack) return;
  const text = (el.noteQuickInput.value || '').trim();
  if (!text) return;
  const ch = inferChapterForPage(appState.activeTrack, appState.page);
  try {
    const res = await apiJson(
      `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/sessions/${encodeURIComponent(appState.sessionId)}/notes`,
      {
        method: 'POST',
        body: JSON.stringify({
          kind: appState.activeNoteKind,
          text,
          page: appState.page,
          chapter: ch,
        }),
      }
    );
    appState.notes.push(res.note);
    el.noteQuickInput.value = '';
    renderNotesList();
    showToast(`${appState.activeNoteKind === 'question' ? '❓ Question' : '💡 Aha-moment'} pinned to p.${appState.page}`);
  } catch (err) {
    showToast(`Could not pin note: ${err.message}`);
  }
}

async function toggleNoteResolved(noteId) {
  if (!appState.activeTrack) return;
  const target = appState.notes.find((n) => n.id === noteId);
  if (!target) return;
  try {
    const res = await apiJson(
      `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/sessions/${encodeURIComponent(appState.sessionId)}/notes/${encodeURIComponent(noteId)}`,
      { method: 'PATCH', body: JSON.stringify({ resolved: !target.resolved }) }
    );
    Object.assign(target, res.note);
    renderNotesList();
  } catch (err) {
    showToast(`Update failed: ${err.message}`);
  }
}

async function deleteNoteById(noteId) {
  if (!appState.activeTrack) return;
  try {
    await apiJson(
      `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/sessions/${encodeURIComponent(appState.sessionId)}/notes/${encodeURIComponent(noteId)}`,
      { method: 'DELETE' }
    );
    appState.notes = appState.notes.filter((n) => n.id !== noteId);
    renderNotesList();
    showToast('Pinned note removed');
  } catch (err) {
    showToast(`Delete failed: ${err.message}`);
  }
}

// =========================================================================
// 1-CLICK WRAP UP SESSION PIPELINE MODAL
// =========================================================================
function openWrapUpModal() {
  if (!appState.activeTrack) return;
  const ch = inferChapterForPage(appState.activeTrack, appState.page);
  el.wrapUpChapterInput.value = String(ch || 1);
  const pages = [...new Set(appState.captures.map((c) => Number(c.page)).filter(Boolean))].sort((a, b) => a - b);
  if (pages.length > 1) {
    el.wrapUpPagesInput.value = `p.${pages[0]}–${Math.max(pages[pages.length - 1], appState.page)}`;
  } else if (pages.length === 1) {
    el.wrapUpPagesInput.value = `p.${pages[0]}–${appState.page}`;
  } else {
    el.wrapUpPagesInput.value = `p.${appState.page}`;
  }
  el.wrapUpResultsBox.classList.add('hidden');
  el.wrapUpModal.classList.remove('hidden');
}

function closeWrapUpModal() {
  el.wrapUpModal.classList.add('hidden');
}

async function runWrapUpPipeline() {
  if (!appState.activeTrack) return;
  const slug = appState.activeTrack.slug;
  el.wrapUpRunBtn.disabled = true;
  el.wrapUpRunBtn.textContent = '⏳ Enriching words, rebuilding Anki & Study Hub...';
  try {
    const activeReaders = (el.readersInput.value || '')
      .split(/[\n,]/)
      .map((s) => s.trim())
      .filter(Boolean);
    const nextReaderName = appState.readers.length
      ? appState.readers[appState.activeReaderIdx % appState.readers.length]
      : '';
    const res = await apiJson(
      `/api/tracks/${encodeURIComponent(slug)}/sessions/${encodeURIComponent(appState.sessionId)}/wrap-up`,
      {
        method: 'POST',
        body: JSON.stringify({
          chapter: Number(el.wrapUpChapterInput.value) || inferChapterForPage(appState.activeTrack, appState.page),
          pagesCovered: el.wrapUpPagesInput.value.trim(),
          stopPage: el.wrapUpSaveBookmark.checked ? appState.page : null,
          scrollRatio: el.wrapUpSaveBookmark.checked ? viewer.getPageScrollRatio(appState.page) : null,
          stopSnippet: el.wrapUpSaveBookmark.checked ? viewer.getVisibleSnippet(appState.page) : '',
          nextReader: nextReaderName,
          readers: activeReaders,
          includeCards: el.wrapUpIncludeCards.checked,
          includeCloze: el.wrapUpIncludeCloze.checked,
          rebuildSite: true,
        }),
      }
    );
    if (res.bookmark) {
      appState.activeTrack.lastBookmark = res.bookmark;
      appState.privateBookmarks[slug] = res.bookmark;
      refreshResumeBookmarkBanner();
    }
    el.wrapUpSummaryGrid.innerHTML = [
      { label: 'Words Curated', val: `${res.capturesCount} (+${res.addedToGlossary} new)`, cls: 'text-jb-amber' },
      { label: 'Flashcards', val: String(res.cardsIncluded), cls: 'text-jb-teal' },
      { label: 'Q&A / Insights', val: String(res.notesCount), cls: 'text-indigo-300' },
      { label: 'Anki + Hub', val: res.siteRebuilt ? '✓ Rebuilt' : 'Skipped', cls: 'text-jb-green' },
    ].map((s) => `
      <div class="rounded-xl bg-jb-elevated border border-jb-border p-2.5">
        <div class="font-bold text-sm ${s.cls}">${escapeHtml(s.val)}</div>
        <div class="text-[10px] text-jb-muted mt-0.5">${escapeHtml(s.label)}</div>
      </div>
    `).join('');
    el.wrapUpRecapTextarea.value = res.hiredcampRecap || '';
    el.wrapUpResultsBox.classList.remove('hidden');
    await Promise.all([loadSessionCaptures(), loadTrackGlossary()]);
    showToast('✅ Session wrapped up! Glossary, Anki, Hub & Study Pack ready.');
  } catch (err) {
    showToast(`Wrap-up failed: ${err.message}`);
  } finally {
    el.wrapUpRunBtn.disabled = false;
    el.wrapUpRunBtn.textContent = '⚡ Run Full Wrap-Up Pipeline';
  }
}

async function promptAddReadingHint() {
  if (!appState.activeTrack) return;
  const title = window.prompt(`Add reading stop/hint on page ${appState.page} (e.g. "Pause & teach back DRY"):`);
  if (!title || !title.trim()) return;
  const kindRaw = (window.prompt('Hint type: stop | swap | tip | question', 'stop') || 'stop').trim().toLowerCase();
  const kind = ['stop', 'swap', 'tip', 'question'].includes(kindRaw) ? kindRaw : 'stop';
  const body = window.prompt('Optional facilitator note / question:', '') || '';
  try {
    const res = await apiJson(`/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/hints`, {
      method: 'POST',
      body: JSON.stringify({ page: appState.page, kind, title: title.trim(), body: body.trim(), y: 0.08 }),
    });
    appState.readingHints = appState.readingHints.filter((h) => h.id !== res.hint.id);
    appState.readingHints.push(res.hint);
    viewer.setCardsAndHints(appState.allCards, appState.readingHints, currentMiniCardId());
    showToast(`Added ${kind} hint on p.${appState.page}`);
  } catch (err) {
    showToast(`Failed to add hint: ${err.message}`);
  }
}

async function handleHintClick(hint) {
  if (appState.spotlightPlaying) stopSpotlightAuto(true);
  const msg = `${hint.title}${hint.body ? `\n\n${hint.body}` : ''}\n\nPress OK to keep, or Cancel to delete this hint.`;
  const keep = window.confirm(msg);
  if (!keep && appState.activeTrack) {
    try {
      await apiJson(
        `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/hints/${encodeURIComponent(hint.id)}`,
        { method: 'DELETE' }
      );
      appState.readingHints = appState.readingHints.filter((h) => h.id !== hint.id);
      viewer.setCardsAndHints(appState.allCards, appState.readingHints, currentMiniCardId());
      showToast('Hint removed');
    } catch (err) {
      showToast(`Delete failed: ${err.message}`);
    }
  }
}

// =========================================================================
// FLOATING WORD-CAPTURE & LOOKUP POPOVER
// =========================================================================
function positionPopover(anchorRect) {
  const pop = el.capturePopover;
  pop.classList.remove('hidden');
  pop.style.maxHeight = '';
  pop.style.overflowY = '';
  pop.style.transformOrigin = 'top left';
  pop.style.transform = `scale(${appState.uiScale})`;
  const popRect = pop.getBoundingClientRect();
  if (appState.spotlightOn) {
    const pos = computeSpotlightSafePosition(pop, popRect.width, popRect.height);
    pop.style.left = `${Math.round(pos.left)}px`;
    pop.style.top = `${Math.round(pos.top)}px`;
    return;
  }
  const margin = 12;
  let left = anchorRect.left + anchorRect.width / 2 - popRect.width / 2;
  left = Math.max(margin, Math.min(window.innerWidth - popRect.width - margin, left));
  let top = anchorRect.top - popRect.height - 10;
  if (top < 64) {
    top = Math.min(window.innerHeight - popRect.height - margin, anchorRect.bottom + 10);
  }
  pop.style.left = `${Math.round(left)}px`;
  pop.style.top = `${Math.round(top)}px`;
}

function closePopover() {
  el.capturePopover.classList.add('hidden');
  appState.popoverPayload = null;
  viewer.clearPreviewSelection();
}

async function openCapturePopover({ term, page, rects, clientRect, fallbackContext = '', existingCapture = null }) {
  hideWordHintTooltip();
  const capturePage = page || appState.page;
  const savedInfo = existingCapture
    ? {
        ipa: existingCapture.ipa || '',
        partOfSpeech: existingCapture.partOfSpeech || '',
        meaning: existingCapture.meaning || '',
        techMeaning: existingCapture.techMeaning || lookupClientSoftwareMeaning(term),
        arabicHint: existingCapture.arabicHint || '',
        syllables: existingCapture.syllables || '',
        source: existingCapture.lookupSource || '',
      }
    : null;
  const instantTech = (savedInfo && savedInfo.techMeaning) || lookupClientSoftwareMeaning(term);
  const hasSavedDict = Boolean(savedInfo && (savedInfo.meaning || savedInfo.ipa || savedInfo.partOfSpeech));
  appState.popoverPayload = {
    term,
    page: capturePage,
    rects,
    fallbackContext,
    existingCapture,
    lookupInfo: hasSavedDict ? savedInfo : (instantTech ? { techMeaning: instantTech } : null),
  };

  el.popTerm.textContent = term;
  if (instantTech) {
    el.popTechMeaning.textContent = instantTech;
    el.popTechBox.classList.remove('hidden');
  } else {
    el.popTechBox.classList.add('hidden');
  }
  const instantPron = getWordReadingHint(term, null, 'a1');
  const instantGuide = (instantPron && instantPron.guide) || splitSyllables(term).join('·');
  const formatPronLine = (ipaStr, sylStr) => [ipaStr, sylStr].filter(Boolean).join(' · ') || instantGuide;

  if (hasSavedDict) {
    el.popIpa.textContent = formatPronLine(savedInfo.ipa, savedInfo.syllables || instantGuide);
    if (savedInfo.partOfSpeech) {
      el.popPos.textContent = savedInfo.partOfSpeech;
      el.popPos.classList.remove('hidden');
    } else {
      el.popPos.classList.add('hidden');
    }
    if (savedInfo.meaning) {
      el.popMeaning.textContent = savedInfo.meaning;
      el.popMeaning.classList.remove('hidden');
    } else if (instantTech) {
      el.popMeaning.textContent = '';
      el.popMeaning.classList.add('hidden');
    } else {
      el.popMeaning.textContent = 'Press P to hear Google Voice or press N to add a note.';
      el.popMeaning.classList.remove('hidden');
    }
    if (savedInfo.arabicHint) {
      el.popArabic.textContent = savedInfo.arabicHint;
      el.popArabic.classList.remove('hidden');
    } else {
      el.popArabic.classList.add('hidden');
    }
  } else {
    el.popPos.classList.add('hidden');
    el.popIpa.textContent = instantGuide || 'Looking up pronunciation...';
    el.popMeaning.textContent = 'Checking glossary & dictionary...';
    el.popMeaning.classList.remove('hidden');
    el.popArabic.classList.add('hidden');
  }
  el.popNoteInput.value = existingCapture ? (existingCapture.note || '') : '';
  el.popCaptureLabel.textContent = existingCapture ? '💾 Update Note' : '✨ Capture Word';
  el.popDeleteBtn.classList.toggle('hidden', !existingCapture);

  positionPopover(clientRect);

  if (hasSavedDict && savedInfo.meaning && savedInfo.ipa && savedInfo.arabicHint) {
    return;
  }

  try {
    const slug = appState.activeTrack ? appState.activeTrack.slug : '';
    const info = await apiJson(`/api/lookup?book=${encodeURIComponent(slug)}&word=${encodeURIComponent(term)}`);
    if (!appState.popoverPayload || appState.popoverPayload.term !== term) return;
    if (!info.techMeaning && instantTech) info.techMeaning = instantTech;
    appState.popoverPayload.lookupInfo = info;
    el.popIpa.textContent = formatPronLine(info.ipa, info.syllables || instantGuide);
    if (info.partOfSpeech) {
      el.popPos.textContent = info.partOfSpeech;
      el.popPos.classList.remove('hidden');
    }
    if (info.meaning) {
      el.popMeaning.textContent = info.meaning;
      el.popMeaning.classList.remove('hidden');
    } else if (info.techMeaning) {
      el.popMeaning.textContent = '';
      el.popMeaning.classList.add('hidden');
    } else {
      el.popMeaning.textContent = 'Quick lookup unavailable (idiom or offline) — press P to hear Google Voice or press N to add a note.';
      el.popMeaning.classList.remove('hidden');
    }
    if (info.techMeaning) {
      el.popTechMeaning.textContent = info.techMeaning;
      el.popTechBox.classList.remove('hidden');
    }
    if (info.arabicHint) {
      el.popArabic.textContent = info.arabicHint;
      el.popArabic.classList.remove('hidden');
    }
    if (appState.spotlightOn) positionPopover(clientRect);
  } catch (_) {
    if (!hasSavedDict) {
      el.popIpa.textContent = 'Press P for Google Voice pronunciation';
      el.popMeaning.textContent = 'Ready to capture with full book sentence context.';
    }
  }
}

function openExistingCapturePopover(item, rect) {
  openCapturePopover({
    term: item.term,
    page: item.page,
    rects: item.rects || [],
    clientRect: rect,
    fallbackContext: item.contextSentence || '',
    existingCapture: item,
  });
}

async function submitPopoverCapture() {
  const payload = appState.popoverPayload;
  if (!payload || !appState.activeTrack) return;

  const note = el.popNoteInput.value.trim();
  const dict = payload.lookupInfo || {};
  const dictFields = {
    ipa: dict.ipa || '',
    partOfSpeech: dict.partOfSpeech || '',
    meaning: dict.meaning || '',
    techMeaning: dict.techMeaning || '',
    arabicHint: dict.arabicHint || '',
    syllables: dict.syllables || '',
    lookupSource: dict.source || '',
  };
  try {
    if (payload.existingCapture) {
      const cid = encodeURIComponent(payload.existingCapture.id);
      const res = await apiJson(
        `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/sessions/${encodeURIComponent(appState.sessionId)}/captures/${cid}`,
        { method: 'PATCH', body: JSON.stringify({ note, ...dictFields }) }
      );
      const idx = appState.captures.findIndex((c) => c.id === res.capture.id);
      if (idx >= 0) appState.captures[idx] = res.capture;
      showToast(`Updated "${res.capture.term}"`);
    } else {
      const res = await apiJson(
        `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/sessions/${encodeURIComponent(appState.sessionId)}/captures`,
        {
          method: 'POST',
          body: JSON.stringify({
            term: payload.term,
            page: payload.page || appState.page,
            contextSentence: payload.fallbackContext || '',
            note,
            rects: payload.rects || [],
            ...dictFields,
          }),
        }
      );
      const idx = appState.captures.findIndex((c) => c.id === res.capture.id);
      if (idx >= 0) appState.captures[idx] = res.capture;
      else appState.captures.push(res.capture);
      showToast(`Captured "${res.capture.term}" with meaning → captures.json`);
    }

    renderWordsList();
    viewer.setCaptures(appState.captures);
    loadAllTrackCaptures();
    window.getSelection()?.removeAllRanges();
    closePopover();
  } catch (err) {
    showToast(`Save failed: ${err.message}`);
  }
}

async function deleteCaptureById(captureId) {
  if (!appState.activeTrack) return;
  try {
    await apiJson(
      `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/sessions/${encodeURIComponent(appState.sessionId)}/captures/${encodeURIComponent(captureId)}`,
      { method: 'DELETE' }
    );
    appState.captures = appState.captures.filter((c) => c.id !== captureId);
    renderWordsList();
    viewer.setCaptures(appState.captures);
    loadAllTrackCaptures();
    closePopover();
    showToast('Capture removed');
  } catch (err) {
    showToast(`Delete failed: ${err.message}`);
  }
}

// =========================================================================
// SIDEBAR: WORDS LIST
// =========================================================================
function renderWordsList() {
  el.wordsCountBadge.textContent = String(appState.captures.length);
  el.wordsEmptyState.classList.toggle('hidden', appState.captures.length > 0);
  const items = [...appState.captures].reverse();
  el.wordsList.innerHTML = items.map((c) => `
    <article class="rounded-xl bg-jb-elevated border border-jb-border p-3 space-y-2">
      <div class="flex items-start justify-between gap-2">
        <button data-jump-page="${c.page}" class="text-left group min-w-0">
          <div class="flex items-center flex-wrap gap-1.5">
            <span class="text-sm font-bold text-jb-bright group-hover:text-jb-amber transition">${escapeHtml(c.term)}</span>
            ${c.partOfSpeech ? `<span class="px-1.5 py-0.5 rounded text-[10px] font-mono bg-teal-500/15 text-jb-teal border border-teal-500/30">${escapeHtml(c.partOfSpeech)}</span>` : ''}
            <span class="px-1.5 py-0.5 rounded text-[10px] font-mono bg-jb-surface border border-jb-border text-jb-muted">p.${c.page}</span>
          </div>
          ${c.ipa ? `<div class="text-[11px] font-mono text-jb-teal mt-0.5">${escapeHtml(c.ipa)}${c.syllables ? ` <span class="text-jb-muted">· ${escapeHtml(c.syllables)}</span>` : ''}</div>` : ''}
        </button>
        <div class="flex items-center gap-1 shrink-0">
          <button data-speak-term="${escapeHtml(c.term)}" title="Pronounce with Google Voice (1x)" class="px-1.5 py-1 rounded-md bg-jb-surface border border-jb-border hover:border-jb-amber text-[11px] text-jb-amber">🔊</button>
          <button data-slow-term="${escapeHtml(c.term)}" title="Slow 0.75x Syllable Audio" class="px-1.5 py-1 rounded-md bg-jb-surface border border-jb-border hover:border-jb-teal text-[11px] text-jb-teal">🐢</button>
          <button data-card-png-id="${escapeHtml(c.id)}" title="Download 1080×1080 'Word of the Day' PNG Social Card" class="px-1.5 py-1 rounded-md bg-jb-surface border border-jb-border hover:border-indigo-400 text-[11px] text-indigo-300">🖼️</button>
          <button data-del-id="${escapeHtml(c.id)}" title="Remove capture" class="px-1.5 py-1 rounded-md bg-jb-surface border border-jb-border hover:border-jb-rose text-[11px] text-jb-muted hover:text-jb-rose">✕</button>
        </div>
      </div>
      ${c.meaning ? `<div class="rounded-lg bg-jb-surface border border-jb-border px-2.5 py-1.5 text-[11px] text-jb-bright leading-relaxed">${escapeHtml(c.meaning)}${c.arabicHint ? `<div class="mt-1 text-jb-teal text-right" dir="rtl">${escapeHtml(c.arabicHint)}</div>` : ''}</div>` : ''}
      ${c.techMeaning ? `<div class="rounded-lg bg-indigo-500/12 border border-indigo-400/35 px-2.5 py-1.5 text-[11px] text-indigo-200 leading-snug"><span class="font-bold text-indigo-300">💻 In Software:</span> ${escapeHtml(c.techMeaning)}</div>` : ''}
      ${c.contextSentence ? `<p class="text-[11px] italic text-jb-text line-clamp-2">“${escapeHtml(c.contextSentence)}”</p>` : ''}
      ${c.note ? `<p class="text-[11px] text-jb-teal font-medium">Note: ${escapeHtml(c.note)}</p>` : ''}
    </article>
  `).join('');

  el.wordsList.querySelectorAll('[data-jump-page]').forEach((btn) => {
    btn.addEventListener('click', () => goToPage(Number(btn.dataset.jumpPage), 'smooth'));
  });
  el.wordsList.querySelectorAll('[data-speak-term]').forEach((btn) => {
    btn.addEventListener('click', () => pronounce(btn.dataset.speakTerm, 1.0));
  });
  el.wordsList.querySelectorAll('[data-slow-term]').forEach((btn) => {
    btn.addEventListener('click', () => pronounce(btn.dataset.slowTerm, 0.75));
  });
  el.wordsList.querySelectorAll('[data-card-png-id]').forEach((btn) => {
    btn.addEventListener('click', () => {
      if (!appState.activeTrack) return;
      const cid = btn.dataset.cardPngId;
      const url = `/api/tracks/${encodeURIComponent(appState.activeTrack.slug)}/sessions/${encodeURIComponent(appState.sessionId)}/captures/${encodeURIComponent(cid)}/card.png`;
      const a = document.createElement('a');
      a.href = url;
      a.download = '';
      document.body.appendChild(a);
      a.click();
      a.remove();
      showToast('Downloading 1080×1080 Word of the Day PNG card...');
    });
  });
  el.wordsList.querySelectorAll('[data-del-id]').forEach((btn) => {
    btn.addEventListener('click', () => deleteCaptureById(btn.dataset.delId));
  });
  if (!el.speakDrillCard.classList.contains('hidden')) {
    renderSpeakDrill();
  }
}

// =========================================================================
// 1-CLICK SPEAK & SHADOW MINI-DRILL (IN WORDS TAB)
// =========================================================================
let drillIndex = 0;
let drillRevealed = false;

function openSpeakDrill() {
  if (!appState.captures.length) {
    showToast('Capture at least 1 word first to run the Speak & Shadow drill');
    return;
  }
  switchSidebarTab('words');
  document.body.classList.remove('zen-mode', 'sidebar-collapsed');
  drillIndex = 0;
  drillRevealed = false;
  el.speakDrillCard.classList.remove('hidden');
  renderSpeakDrill();
  const current = appState.captures[drillIndex];
  if (current) pronounce(current.term, 1.0);
}

function renderSpeakDrill() {
  const list = appState.captures;
  if (!list.length) {
    el.speakDrillCard.classList.add('hidden');
    return;
  }
  drillIndex = ((drillIndex % list.length) + list.length) % list.length;
  const item = list[drillIndex];
  const hint = getWordReadingHint(item.term, null);

  el.drillCounter.textContent = `${drillIndex + 1} / ${list.length}`;
  el.drillTerm.textContent = item.term;
  if (item.partOfSpeech) {
    el.drillPos.textContent = item.partOfSpeech;
    el.drillPos.classList.remove('hidden');
  } else {
    el.drillPos.classList.add('hidden');
  }
  const guideParts = [];
  if (item.ipa) guideParts.push(item.ipa);
  if (item.syllables || (hint && hint.guide)) guideParts.push(item.syllables || hint.guide);
  el.drillGuide.textContent = guideParts.join(' · ') || 'Listen & repeat aloud';

  el.drillRevealBox.classList.toggle('hidden', !drillRevealed);
  el.drillRevealBtn.textContent = drillRevealed ? '🙈 Hide Meaning & Quote' : '👁 Reveal Meaning & Book Quote';
  el.drillMeaning.textContent = item.meaning || 'Explain this word in your own words.';
  if (item.techMeaning) {
    el.drillTech.textContent = `💻 In Software: ${item.techMeaning}`;
    el.drillTech.classList.remove('hidden');
  } else {
    el.drillTech.classList.add('hidden');
  }
  if (item.arabicHint) {
    el.drillArabic.textContent = item.arabicHint;
    el.drillArabic.classList.remove('hidden');
  } else {
    el.drillArabic.classList.add('hidden');
  }
  if (item.contextSentence) {
    el.drillQuote.textContent = `“${item.contextSentence}”`;
    el.drillQuote.classList.remove('hidden');
  } else {
    el.drillQuote.classList.add('hidden');
  }
  el.drillPrompt.textContent = `Speak aloud: Use "${item.term}" in a 1-sentence standup update or PR review comment.`;
}

function triggerWordExport(fmt, forceIncludeCards = null, forceIncludeCloze = null) {
  if (!appState.activeTrack) return;
  const slug = encodeURIComponent(appState.activeTrack.slug);
  const scope = el.exportScopeSelect.value;
  const includeCards = fmt === 'pdf' && (forceIncludeCards !== null ? forceIncludeCards : el.exportIncludeCards.checked);
  const includeCloze = fmt === 'pdf' && (forceIncludeCloze !== null ? forceIncludeCloze : el.exportIncludeCloze.checked);
  let url =
    scope === 'book'
      ? `/api/tracks/${slug}/export-words.${fmt}`
      : `/api/tracks/${slug}/sessions/${encodeURIComponent(appState.sessionId)}/export.${fmt}`;
  const params = new URLSearchParams();
  if (includeCards) {
    params.set('includeCards', '1');
    if (scope === 'session' && el.cardsThisChapterOnly.checked) {
      const chNum = inferChapterForPage(appState.activeTrack, appState.page);
      if (chNum) params.set('chapter', String(chNum));
    }
  }
  if (includeCloze) {
    params.set('includeCloze', '1');
  }
  const activeReaders = (el.readersInput.value || '')
    .split(/[\n,]/)
    .map((s) => s.trim())
    .filter(Boolean);
  if (activeReaders.length) {
    params.set('readers', activeReaders.join(','));
  }
  const qs = params.toString();
  if (qs) url += `?${qs}`;
  const a = document.createElement('a');
  a.href = url;
  a.download = '';
  document.body.appendChild(a);
  a.click();
  a.remove();
  const label = fmt === 'pdf' ? (includeCards ? 'Words + Flashcards PDF' : 'Vocabulary PDF') : 'UTF-8 CSV';
  showToast(`Downloading ${label} (${scope === 'book' ? 'all book sessions' : appState.sessionId})...`);
}

// =========================================================================
// SIDEBAR: CHAPTER FLASHCARDS
// =========================================================================
function currentMiniCardId() {
  const card = appState.filteredCards[appState.cardIndex];
  return card ? card.id : null;
}

function jumpToCardPassage(card, behavior = 'smooth') {
  if (!card || !card.pdfAnchor || !card.pdfAnchor.page) {
    showToast('No linked PDF page on this card yet');
    return;
  }
  const targetPage = Number(card.pdfAnchor.page);
  goToPage(targetPage, behavior);
  viewer.highlightCardAnchor(card.id, targetPage);
  showToast(`Jumped to p.${targetPage} · ${card.pdfAnchor.sectionTitle || card.tipName}`);
}

function openCardInSidebar(card, scrollToPassage = true) {
  if (!card) return;
  document.body.classList.remove('zen-mode', 'sidebar-collapsed');
  switchSidebarTab('cards');
  let idx = appState.filteredCards.findIndex((c) => c.id === card.id);
  if (idx < 0) {
    el.cardsThisChapterOnly.checked = false;
    appState.filteredCards = [...appState.allCards];
    idx = appState.filteredCards.findIndex((c) => c.id === card.id);
  }
  if (idx >= 0) {
    appState.cardIndex = idx;
    appState.cardFlipped = false;
    renderMiniCard();
    if (scrollToPassage) jumpToCardPassage(card, 'smooth');
    else if (card.pdfAnchor?.page) viewer.highlightCardAnchor(card.id, Number(card.pdfAnchor.page));
  }
}

function refreshMiniCards(preserveCardId = null) {
  const chNum = appState.activeTrack ? inferChapterForPage(appState.activeTrack, appState.page) : 1;
  const onlyCurrent = el.cardsThisChapterOnly.checked;
  appState.filteredCards = onlyCurrent
    ? appState.allCards.filter((c) => Number(c.chapter) === Number(chNum))
    : [...appState.allCards];
  if (preserveCardId) {
    const found = appState.filteredCards.findIndex((c) => c.id === preserveCardId);
    appState.cardIndex = found >= 0 ? found : 0;
  } else {
    appState.cardIndex = 0;
  }
  appState.cardFlipped = false;
  renderMiniCard();
}

function renderMiniCard() {
  const total = appState.filteredCards.length;
  el.miniCardCounter.textContent = total ? `${appState.cardIndex + 1} / ${total}` : '0 / 0';
  el.miniCardEmpty.classList.toggle('hidden', total > 0);
  el.miniCardStage.classList.toggle('hidden', total === 0);
  if (!total) return;

  const card = appState.filteredCards[appState.cardIndex];
  const tipPrefix = card.tipNumber ? `TIP ${card.tipNumber} · ` : '';
  el.miniCardBadge.textContent = `${tipPrefix}CH ${card.chapter} · ${(card.cardStyle || 'concept').toUpperCase()}`;
  el.miniCardQuestion.textContent = card.question;
  el.miniCardAnswer.textContent = card.answer;
  el.miniCardDiscussion.textContent = card.discussion || 'How does this apply to your work?';
  el.miniCardBack.classList.toggle('hidden', !appState.cardFlipped);
  el.miniCardFaceHint.textContent = appState.cardFlipped ? 'Showing answer (X)' : 'Flip (X)';

  // Render deterministic PDF Anchor + Related Sections
  const anchor = card.pdfAnchor;
  const related = Array.isArray(card.relatedSections) ? card.relatedSections : [];
  if (anchor && anchor.page) {
    el.miniCardAnchorBox.classList.remove('hidden');
    const secLabel = anchor.sectionTitle ? ` · ${anchor.sectionTitle}` : '';
    el.miniAnchorLabel.textContent = `📍 p.${anchor.page}${secLabel}`;
  } else {
    el.miniCardAnchorBox.classList.add('hidden');
  }

  if (related.length) {
    el.miniRelatedBox.classList.remove('hidden');
    el.miniRelatedList.innerHTML = related.map((rel, idx) => `
      <button type="button" data-rel-idx="${idx}" class="px-2 py-1 rounded-lg bg-jb-surface border border-jb-border hover:border-jb-amber text-[11px] text-jb-bright transition text-left">
        ${escapeHtml(rel.label)} <span class="font-mono text-jb-amber">p.${rel.page}</span>
      </button>
    `).join('');
    el.miniRelatedList.querySelectorAll('[data-rel-idx]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const rel = related[Number(btn.dataset.relIdx)];
        if (!rel) return;
        goToPage(Number(rel.page), 'auto');
        if (rel.cardId) {
          const targetCard = appState.allCards.find((c) => c.id === rel.cardId);
          if (targetCard) openCardInSidebar(targetCard, false);
        }
        showToast(`Connected section: ${rel.label} (p.${rel.page})`);
      });
    });
  } else {
    el.miniRelatedBox.classList.add('hidden');
    el.miniRelatedList.innerHTML = '';
  }
}

// =========================================================================
// SIDEBAR: DISCUSSION TIMER & READ-ALOUD TURN QUEUE
// =========================================================================
function formatTime(sec) {
  return `${String(Math.floor(sec / 60)).padStart(2, '0')}:${String(sec % 60).padStart(2, '0')}`;
}

function updateTimerUI() {
  const text = formatTime(timerRemaining);
  el.headerTimerLabel.textContent = text;
  el.sidebarTimerDisplay.textContent = text;
  el.timerToggleText.textContent = timerRunning ? 'Pause Timer' : 'Start Timer';
  el.headerTimerDot.className = timerRunning
    ? 'w-2 h-2 rounded-full bg-jb-teal animate-pulse'
    : 'w-2 h-2 rounded-full bg-jb-muted';
}

function playChime() {
  if (timerMuted) return;
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    const now = ctx.currentTime;
    [523.25, 659.25, 783.99].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now + i * 0.14);
      gain.gain.setValueAtTime(0.08, now + i * 0.14);
      gain.gain.exponentialRampToValueAtTime(0.0001, now + i * 0.14 + 0.75);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now + i * 0.14);
      osc.stop(now + i * 0.14 + 0.8);
    });
  } catch (_) {}
}

function toggleTimer() {
  if (timerRunning) {
    clearInterval(timerInterval);
    timerRunning = false;
  } else {
    if (timerRemaining <= 0) timerRemaining = timerDuration;
    timerRunning = true;
    timerInterval = setInterval(() => {
      timerRemaining--;
      if (timerRemaining <= 0) {
        timerRemaining = 0;
        clearInterval(timerInterval);
        timerRunning = false;
        playChime();
        showToast('⏰ Discussion time is up!');
      }
      updateTimerUI();
    }, 1000);
  }
  updateTimerUI();
}

function renderReadersUI() {
  const hasReaders = appState.readers.length > 0;
  if (hasReaders) {
    appState.activeReaderIdx = appState.activeReaderIdx % appState.readers.length;
    const active = appState.readers[appState.activeReaderIdx];
    el.currentReaderLabel.textContent = active;
    el.activeReaderName.textContent = active;
  } else {
    el.currentReaderLabel.textContent = 'Add names below';
    el.activeReaderName.textContent = 'Set readers';
  }
}

function nextReader() {
  if (!appState.readers.length) {
    switchSidebarTab('session');
    document.body.classList.remove('sidebar-collapsed', 'zen-mode');
    el.readersInput.focus();
    return;
  }
  appState.activeReaderIdx = (appState.activeReaderIdx + 1) % appState.readers.length;
  renderReadersUI();
  scheduleStateSave();
  showToast(`Next reader: ${appState.readers[appState.activeReaderIdx]}`);
}

function switchSidebarTab(tabName) {
  appState.activeSidebarTab = tabName;
  const map = { words: el.tabWords, cards: el.tabCards, session: el.tabSession };
  Object.entries(map).forEach(([k, node]) => node.classList.toggle('hidden', k !== tabName));
  document.querySelectorAll('.sidebar-tab').forEach((btn) => {
    const active = btn.dataset.tab === tabName;
    btn.classList.toggle('border-jb-amber', active);
    btn.classList.toggle('text-jb-amber', active);
    btn.classList.toggle('border-transparent', !active);
    btn.classList.toggle('text-jb-muted', !active);
  });
}

function promptManualAddWord() {
  const word = window.prompt('Enter an English word or idiom to capture on this page:');
  if (!word || !word.trim()) return;
  openCapturePopover({
    term: word.trim(),
    page: appState.page,
    rects: [],
    clientRect: el.manualAddWordBtn.getBoundingClientRect(),
    fallbackContext: '',
  });
}

// =========================================================================
// EVENT BINDINGS & FULL KEYBOARD CONTROL
// =========================================================================
function bindEvents() {
  el.bookSelect.addEventListener('change', () => {
    selectTrack(el.bookSelect.value);
    el.bookSelect.blur();
  });

  const syncSessionInputWidth = () => {
    el.sessionInput.style.width = `${Math.max(14, (el.sessionInput.value || '').length + 3)}ch`;
  };
  el.sessionInput.addEventListener('input', syncSessionInputWidth);
  el.sessionInput.addEventListener('change', () => {
    appState.sessionId = sanitizeSessionId(el.sessionInput.value);
    el.sessionInput.value = appState.sessionId;
    syncSessionInputWidth();
    loadSessionCaptures();
    loadSessionNotes();
    scheduleStateSave();
    showToast(`Active session: ${appState.sessionId}`);
    el.sessionInput.blur();
  });

  el.chapterSelect.addEventListener('change', () => {
    goToPage(Number(el.chapterSelect.value) || 1, 'auto');
    el.chapterSelect.blur();
  });
  el.exportScopeSelect.addEventListener('change', () => el.exportScopeSelect.blur());

  el.prevPageBtn.addEventListener('click', () => goToPage(appState.page - 1, 'smooth'));
  el.nextPageBtn.addEventListener('click', () => goToPage(appState.page + 1, 'smooth'));
  const commitPageInput = () => {
    const target = Number(el.pageInput.value);
    if (target >= 1 && target <= viewer.numPages) {
      goToPage(target, 'auto');
    } else {
      el.pageInput.value = String(appState.page);
    }
    el.pageInput.blur();
  };
  el.pageInput.addEventListener('change', commitPageInput);
  el.pageInput.addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter') {
      ev.preventDefault();
      commitPageInput();
    } else if (ev.key === 'Escape') {
      ev.preventDefault();
      el.pageInput.value = String(appState.page);
      el.pageInput.blur();
    }
  });

  const commitZoomInput = () => {
    const pct = Number(el.zoomInput.value);
    if (!Number.isFinite(pct) || pct <= 0) {
      el.zoomInput.value = String(Math.round(appState.scale * 100));
      return;
    }
    const clampedPct = Math.max(75, Math.min(250, Math.round(pct)));
    applyZoom(clampedPct / 100, true);
  };
  el.zoomInput.addEventListener('change', commitZoomInput);
  el.zoomInput.addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter') {
      ev.preventDefault();
      commitZoomInput();
      el.zoomInput.blur();
    } else if (ev.key === 'Escape') {
      ev.preventDefault();
      el.zoomInput.value = String(Math.round(appState.scale * 100));
      el.zoomInput.blur();
    }
  });

  el.zoomOutBtn.addEventListener('click', () => {
    applyZoom(appState.scale - 0.15, true);
    el.zoomOutBtn.blur();
  });
  el.zoomInBtn.addEventListener('click', () => {
    applyZoom(appState.scale + 0.15, true);
    el.zoomInBtn.blur();
  });
  el.zoomResetBtn.addEventListener('click', async () => {
    const fit = await viewer.computeFitWidthScale(appState.page, el.pdfStage.clientWidth);
    applyZoom(fit, true);
    el.zoomResetBtn.blur();
  });

  // Independent App UI Zoom controls (header & sidebar only; PDF canvas stays untouched)
  el.uiZoomOutBtn.addEventListener('click', () => {
    applyUiZoom(appState.uiScale - 0.05, true);
    el.uiZoomOutBtn.blur();
  });
  el.uiZoomResetBtn.addEventListener('click', () => {
    applyUiZoom(1.0, true);
    el.uiZoomResetBtn.blur();
  });
  el.uiZoomInBtn.addEventListener('click', () => {
    applyUiZoom(appState.uiScale + 0.05, true);
    el.uiZoomInBtn.blur();
  });

  document.querySelectorAll('.pdf-theme-btn').forEach((btn) => {
    btn.addEventListener('click', () => applyPdfTheme(btn.dataset.pdfTheme));
  });

  el.spotlightBtn.addEventListener('click', toggleSpotlight);
  el.hintsToggleBtn.addEventListener('click', toggleHintsVisibility);
  el.addHintBtn.addEventListener('click', promptAddReadingHint);
  el.miniJumpToPassageBtn.addEventListener('click', () => {
    const card = appState.filteredCards[appState.cardIndex];
    if (card) jumpToCardPassage(card, 'smooth');
  });
  el.spotlightCloseBtn.addEventListener('click', toggleSpotlight);
  el.spotlightPlayPauseBtn.addEventListener('click', toggleSpotlightAuto);
  el.spotlightSlowerBtn.addEventListener('click', () => setSpotlightSpeed(appState.spotlightSpeed - 1));
  el.spotlightFasterBtn.addEventListener('click', () => setSpotlightSpeed(appState.spotlightSpeed + 1));
  el.spotlightSkipBtn.addEventListener('click', () => skipSpotlightWhitespace());
  el.spotlightAutoSkipBtn.addEventListener('click', () => {
    appState.spotlightAutoSkip = !appState.spotlightAutoSkip;
    updateSpotlightHudUI();
    showToast(appState.spotlightAutoSkip ? 'Auto-Skip blank gaps ON' : 'Auto-Skip blank gaps OFF');
  });
  document.querySelectorAll('.spot-speed-btn').forEach((btn) => {
    btn.addEventListener('click', () => setSpotlightSpeed(Number(btn.dataset.spotSpeed)));
  });
  el.spotlightMouseBtn.addEventListener('click', () => {
    appState.spotlightFollowMouse = !appState.spotlightFollowMouse;
    if (appState.spotlightFollowMouse && appState.spotlightPlaying) stopSpotlightAuto(true);
    updateSpotlightHudUI();
    showToast(appState.spotlightFollowMouse ? 'Spotlight follows mouse' : 'Spotlight locked in place');
  });

  el.pdfStage.addEventListener('mousemove', (ev) => {
    if (appState.spotlightOn && appState.spotlightFollowMouse && !appState.spotlightPlaying) {
      updateSpotlightPosition(ev.clientY);
    }
  });

  // PopClip-proof PDF word click & multi-word drag capture (zero native OS text selection!)
  let dragStartPt = null;
  let dragLastPayload = null;

  el.pdfPagesContainer.addEventListener('mousedown', (ev) => {
    if (ev.button !== 0) return;
    if (ev.target.closest('.pdf-link-hotspot, .word-hint-ruby, .capture-highlight, .card-anchor-highlight, .card-anchor-pin, .reading-hint-pill')) return;
    if (!ev.target.closest('.textLayer')) return;

    // Prevent native browser selection so macOS PopClip never pops up!
    // Keep Spotlight gliding smoothly without interrupting the active reader.
    ev.preventDefault();
    window.getSelection()?.removeAllRanges();

    dragStartPt = viewer.getCaretPoint(ev.clientX, ev.clientY);
    dragLastPayload = null;
    if (dragStartPt) {
      const preview = viewer.buildRangePayload(dragStartPt, dragStartPt);
      if (preview) {
        dragLastPayload = preview;
        viewer.setPreviewSelection(preview.page, preview.rects);
      }
    }
  });

  window.addEventListener('mousemove', (ev) => {
    lastPointerPos.x = ev.clientX;
    lastPointerPos.y = ev.clientY;
    if (!dragStartPt) return;
    const currPt = viewer.getCaretPoint(ev.clientX, ev.clientY);
    if (!currPt || currPt.slotEl !== dragStartPt.slotEl) return;
    const preview = viewer.buildRangePayload(dragStartPt, currPt);
    if (preview) {
      dragLastPayload = preview;
      viewer.setPreviewSelection(preview.page, preview.rects);
    }
  });

  window.addEventListener('mouseup', (ev) => {
    if (!dragStartPt) return;
    const endPt = viewer.getCaretPoint(ev.clientX, ev.clientY) || dragStartPt;
    const payload = viewer.buildRangePayload(dragStartPt, endPt) || dragLastPayload;
    dragStartPt = null;
    dragLastPayload = null;
    window.getSelection()?.removeAllRanges();
    if (!payload) {
      viewer.clearPreviewSelection();
      return;
    }
    viewer.setPreviewSelection(payload.page, payload.rects);
    openCapturePopover(payload);
  });

  el.zenBtn.addEventListener('click', () => {
    document.body.classList.toggle('zen-mode');
    showToast(document.body.classList.contains('zen-mode') ? 'Zen Mode ON (F to exit)' : 'Zen Mode OFF');
  });
  el.sidebarToggleBtn.addEventListener('click', () => {
    document.body.classList.remove('zen-mode');
    document.body.classList.toggle('sidebar-collapsed');
  });

  document.querySelectorAll('.sidebar-tab').forEach((btn) => {
    btn.addEventListener('click', () => switchSidebarTab(btn.dataset.tab));
  });

  el.startDrillBtn.addEventListener('click', openSpeakDrill);
  el.closeDrillBtn.addEventListener('click', () => el.speakDrillCard.classList.add('hidden'));
  el.drillPlayBtn.addEventListener('click', () => {
    const item = appState.captures[drillIndex];
    if (item) pronounce(item.term, 1.0);
  });
  el.drillSlowBtn.addEventListener('click', () => {
    const item = appState.captures[drillIndex];
    if (item) pronounce(item.term, 0.75);
  });
  el.drillRevealBtn.addEventListener('click', () => {
    drillRevealed = !drillRevealed;
    renderSpeakDrill();
  });
  el.drillPrevBtn.addEventListener('click', () => {
    drillIndex--;
    drillRevealed = false;
    renderSpeakDrill();
  });
  el.drillNextBtn.addEventListener('click', () => {
    drillIndex++;
    drillRevealed = false;
    renderSpeakDrill();
  });

  el.manualAddWordBtn.addEventListener('click', promptManualAddWord);
  el.exportWordsPdfBtn.addEventListener('click', () => triggerWordExport('pdf'));
  el.exportWordsCsvBtn.addEventListener('click', () => triggerWordExport('csv'));
  el.cardsExportPdfBtn.addEventListener('click', () => triggerWordExport('pdf', true));

  // CEFR Hint-Level Dial (A1/A2 · B1/B2 · C1)
  document.querySelectorAll('.hint-level-btn').forEach((btn) => {
    btn.addEventListener('click', () => setHintLevel(btn.dataset.hintLevel, true));
  });

  // Exact "Where We Stopped" Bookmark & Resume Banner
  el.bookmarkStopBtn.addEventListener('click', saveCurrentBookmark);
  el.resumeJumpBtn.addEventListener('click', () => {
    const bm = appState.activeResumeBookmark;
    if (!bm || !bm.page) return;
    goToPage(Number(bm.page), 'auto');
    if (bm.scrollRatio) {
      setTimeout(() => viewer.scrollToPageRatio(Number(bm.page), bm.scrollRatio, 'auto'), 120);
    }
    el.resumeBookmarkBanner.classList.add('hidden');
    showToast(`Resumed at Ch ${bm.chapter || '?'} · p.${bm.page}`);
  });
  el.resumeDismissBtn.addEventListener('click', () => {
    el.resumeBookmarkBanner.classList.add('hidden');
  });

  // Live Question Parking Lot & Aha-Moments
  el.noteKindQuestionBtn.addEventListener('click', () => setActiveNoteKind('question'));
  el.noteKindInsightBtn.addEventListener('click', () => setActiveNoteKind('insight'));
  el.noteAddBtn.addEventListener('click', submitQuickNote);
  el.noteQuickInput.addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter') {
      ev.preventDefault();
      submitQuickNote();
    } else if (ev.key === 'Escape') {
      el.noteQuickInput.blur();
    }
  });

  // 1-Click Wrap-Up Session Modal
  el.openWrapUpBtn.addEventListener('click', openWrapUpModal);
  el.wrapUpCloseBtn.addEventListener('click', closeWrapUpModal);
  el.wrapUpRunBtn.addEventListener('click', runWrapUpPipeline);
  el.wrapUpCopyBtn.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(el.wrapUpRecapTextarea.value || '');
      showToast('📋 Bilingual HiredCamp recap copied to clipboard!');
    } catch (_) {
      el.wrapUpRecapTextarea.select();
      document.execCommand('copy');
      showToast('📋 Recap copied!');
    }
  });
  el.wrapUpDownloadPdfBtn.addEventListener('click', () => {
    triggerWordExport('pdf', el.wrapUpIncludeCards.checked, el.wrapUpIncludeCloze.checked);
  });
  el.wrapUpDownloadCsvBtn.addEventListener('click', () => triggerWordExport('csv'));

  el.popListenBtn.addEventListener('click', () => {
    if (appState.popoverPayload) pronounce(appState.popoverPayload.term, 1.0);
  });
  el.popSlowBtn.addEventListener('click', () => {
    if (appState.popoverPayload) pronounce(appState.popoverPayload.term, 0.75);
  });
  el.whListenBtn.addEventListener('click', (ev) => {
    ev.stopPropagation();
    if (activeWordHintTerm) pronounce(activeWordHintTerm, 1.0);
  });
  el.whSlowBtn.addEventListener('click', (ev) => {
    ev.stopPropagation();
    if (activeWordHintTerm) pronounce(activeWordHintTerm, 0.75);
  });
  el.whCloseBtn.addEventListener('click', (ev) => {
    ev.stopPropagation();
    hideWordHintTooltip();
  });
  el.coachModeBtn.addEventListener('click', () => {
    setAutoHoverCoach(!appState.autoHoverCoach, true);
    el.coachModeBtn.blur();
  });
  document.addEventListener('mousedown', (ev) => {
    if (el.wordHintTooltip.classList.contains('hidden')) return;
    if (el.wordHintTooltip.contains(ev.target)) return;
    hideWordHintTooltip();
  });
  el.wordHintTooltip.addEventListener('mouseenter', () => {
    clearTimeout(wordHintHideTimer);
    clearTimeout(wordHintSwitchTimer);
  });
  el.wordHintTooltip.addEventListener('mouseleave', () => scheduleHideWordHintTooltip());
  el.popCloseBtn.addEventListener('click', closePopover);
  el.popCaptureBtn.addEventListener('click', submitPopoverCapture);
  el.popDeleteBtn.addEventListener('click', () => {
    if (appState.popoverPayload?.existingCapture) {
      deleteCaptureById(appState.popoverPayload.existingCapture.id);
    }
  });
  el.popNoteInput.addEventListener('keydown', (ev) => {
    if (ev.key === 'Enter') {
      ev.preventDefault();
      submitPopoverCapture();
    } else if (ev.key === 'Escape') {
      ev.preventDefault();
      el.popNoteInput.blur();
      closePopover();
    }
  });

  document.addEventListener('mousedown', (ev) => {
    if (el.capturePopover.classList.contains('hidden')) return;
    if (el.capturePopover.contains(ev.target)) return;
    if (ev.target.closest('.textLayer') || ev.target.closest('.capture-highlight')) return;
    closePopover();
  });

  // Mini Flashcards
  el.cardsThisChapterOnly.addEventListener('change', refreshMiniCards);
  const flipMini = () => {
    if (!appState.filteredCards.length) return;
    appState.cardFlipped = !appState.cardFlipped;
    renderMiniCard();
  };
  const prevMini = () => {
    if (!appState.filteredCards.length) return;
    appState.cardIndex = (appState.cardIndex - 1 + appState.filteredCards.length) % appState.filteredCards.length;
    appState.cardFlipped = false;
    renderMiniCard();
    if (el.cardsAutoSyncPdf.checked) jumpToCardPassage(appState.filteredCards[appState.cardIndex], 'smooth');
  };
  const nextMini = () => {
    if (!appState.filteredCards.length) return;
    appState.cardIndex = (appState.cardIndex + 1) % appState.filteredCards.length;
    appState.cardFlipped = false;
    renderMiniCard();
    if (el.cardsAutoSyncPdf.checked) jumpToCardPassage(appState.filteredCards[appState.cardIndex], 'smooth');
  };
  el.miniCardBox.addEventListener('click', flipMini);
  el.miniFlipBtn.addEventListener('click', flipMini);
  el.miniPrevBtn.addEventListener('click', prevMini);
  el.miniNextBtn.addEventListener('click', nextMini);

  // Timer
  el.headerTimerBtn.addEventListener('click', toggleTimer);
  el.timerToggleBtn.addEventListener('click', toggleTimer);
  el.timerResetBtn.addEventListener('click', () => {
    clearInterval(timerInterval);
    timerRunning = false;
    timerRemaining = timerDuration;
    updateTimerUI();
  });
  el.muteTimerBtn.addEventListener('click', () => {
    timerMuted = !timerMuted;
    el.muteTimerBtn.textContent = timerMuted ? '🔕 Muted' : '🔔 Sound On';
  });
  document.querySelectorAll('.timer-preset-btn').forEach((btn) => {
    btn.addEventListener('click', () => {
      clearInterval(timerInterval);
      timerRunning = false;
      timerDuration = Number(btn.dataset.mins) * 60;
      timerRemaining = timerDuration;
      document.querySelectorAll('.timer-preset-btn').forEach((b) => {
        const active = b === btn;
        b.className = active
          ? 'timer-preset-btn py-1.5 rounded-lg text-xs font-mono border border-jb-teal bg-teal-500/15 text-jb-teal font-semibold'
          : 'timer-preset-btn py-1.5 rounded-lg text-xs font-mono border border-jb-border bg-jb-surface hover:border-jb-teal text-jb-bright';
      });
      updateTimerUI();
    });
  });

  // Readers
  el.activeReaderPill.addEventListener('click', nextReader);
  el.nextReaderBtn.addEventListener('click', nextReader);
  el.readersInput.addEventListener('input', () => {
    appState.readers = el.readersInput.value
      .split(/[\n,]+/)
      .map((s) => s.trim())
      .filter(Boolean);
    renderReadersUI();
    scheduleStateSave();
  });

  // Keyboard-driven shortcuts (every single one labeled on screen!)
  document.addEventListener('keydown', async (ev) => {
    const tag = (ev.target && ev.target.tagName ? ev.target.tagName : '').toLowerCase();
    const isTyping = tag === 'input' || tag === 'textarea' || tag === 'select';

    // Cmd/Ctrl + (+ / = / - / 0) zooms the App UI independently of the PDF book zoom (- / + / 0 / Z)
    if ((ev.metaKey || ev.ctrlKey) && !ev.altKey) {
      if (ev.key === '+' || ev.key === '=' || ev.code === 'Equal' || ev.code === 'NumpadAdd') {
        ev.preventDefault();
        applyUiZoom(appState.uiScale + 0.05, true);
        return;
      }
      if (ev.key === '-' || ev.key === '_' || ev.code === 'Minus' || ev.code === 'NumpadSubtract') {
        ev.preventDefault();
        applyUiZoom(appState.uiScale - 0.05, true);
        return;
      }
      if (ev.key === '0' || ev.code === 'Digit0' || ev.code === 'Numpad0') {
        ev.preventDefault();
        applyUiZoom(1.0, true);
        return;
      }
      return;
    }
    if (ev.altKey) return;
    if (!el.wrapUpModal.classList.contains('hidden')) {
      if (ev.key === 'Escape') {
        ev.preventDefault();
        closeWrapUpModal();
      }
      return;
    }
    const popoverOpen = !el.capturePopover.classList.contains('hidden');

    if (popoverOpen) {
      if (ev.key === 'Escape') {
        ev.preventDefault();
        closePopover();
        return;
      }
      if (!isTyping) {
        const k = ev.key.toLowerCase();
        if (ev.code === 'Space' && appState.spotlightOn) {
          ev.preventDefault();
          toggleSpotlightAuto();
          return;
        }
        if (ev.key === 'Enter') {
          ev.preventDefault();
          submitPopoverCapture();
          return;
        }
        if (k === 'p') {
          ev.preventDefault();
          if (appState.popoverPayload) pronounce(appState.popoverPayload.term, 1.0);
          return;
        }
        if (k === 's') {
          ev.preventDefault();
          if (appState.popoverPayload) pronounce(appState.popoverPayload.term, 0.75);
          return;
        }
        if (k === 'n') {
          ev.preventDefault();
          el.popNoteInput.focus();
          return;
        }
        if ((k === 'd' || ev.key === 'Backspace' || ev.key === 'Delete') && appState.popoverPayload?.existingCapture) {
          ev.preventDefault();
          deleteCaptureById(appState.popoverPayload.existingCapture.id);
          return;
        }
      }
      return;
    }

    if (isTyping) return;
    if (ev.key === 'Escape' && !el.wordHintTooltip.classList.contains('hidden')) {
      ev.preventDefault();
      hideWordHintTooltip();
      return;
    }
    const key = ev.key.toLowerCase();

    if (ev.shiftKey && ev.key === 'ArrowUp' && appState.spotlightOn) {
      ev.preventDefault();
      updateSpotlightPosition(appState.spotlightY - 28);
    } else if (ev.shiftKey && ev.key === 'ArrowDown' && appState.spotlightOn) {
      ev.preventDefault();
      updateSpotlightPosition(appState.spotlightY + 28);
    } else if (ev.key === 'ArrowRight') {
      ev.preventDefault();
      goToPage(appState.page + 1, 'smooth');
    } else if (ev.key === 'ArrowLeft') {
      ev.preventDefault();
      goToPage(appState.page - 1, 'smooth');
    } else if (key === 'j') {
      ev.preventDefault();
      el.pdfStage.scrollBy({ top: 180, behavior: 'smooth' });
    } else if (key === 'k') {
      ev.preventDefault();
      el.pdfStage.scrollBy({ top: -180, behavior: 'smooth' });
    } else if (ev.key === '+' || ev.key === '=' || ev.code === 'Equal' || ev.code === 'NumpadAdd') {
      ev.preventDefault();
      applyZoom(appState.scale + 0.15, true);
    } else if (ev.key === '-' || ev.key === '_' || ev.code === 'Minus' || ev.code === 'NumpadSubtract') {
      ev.preventDefault();
      applyZoom(appState.scale - 0.15, true);
    } else if (key === '0' || ev.code === 'Digit0' || ev.code === 'Numpad0') {
      ev.preventDefault();
      const fit = await viewer.computeFitWidthScale(appState.page, el.pdfStage.clientWidth);
      applyZoom(fit, true);
    } else if (key === 'z' || ev.code === 'KeyZ') {
      ev.preventDefault();
      el.zoomInput.focus();
      el.zoomInput.select();
      showToast('Type zoom % (75–250) and press Enter');
    } else if (ev.code === 'Space' && appState.spotlightOn) {
      ev.preventDefault();
      toggleSpotlightAuto();
    } else if (appState.spotlightOn && ['1', '2', '3', '4', '5', '6', '7'].includes(ev.key)) {
      ev.preventDefault();
      setSpotlightSpeed(Number(ev.key));
    } else if (ev.key === ',' && appState.spotlightOn) {
      ev.preventDefault();
      setSpotlightSpeed(appState.spotlightSpeed - 1);
    } else if (ev.key === '.' && appState.spotlightOn) {
      ev.preventDefault();
      setSpotlightSpeed(appState.spotlightSpeed + 1);
    } else if (key === 'n' && appState.spotlightOn) {
      ev.preventDefault();
      skipSpotlightWhitespace();
    } else if (key === 'm' && appState.spotlightOn) {
      ev.preventDefault();
      appState.spotlightFollowMouse = !appState.spotlightFollowMouse;
      if (appState.spotlightFollowMouse && appState.spotlightPlaying) stopSpotlightAuto(true);
      updateSpotlightHudUI();
      showToast(appState.spotlightFollowMouse ? 'Spotlight follows mouse' : 'Spotlight locked in place');
    } else if (key === 'e' || ev.code === 'KeyE') {
      ev.preventDefault();
      peekWordUnderMouse();
    } else if (key === 'h') {
      ev.preventDefault();
      toggleHintsVisibility();
    } else if (key === 'i') {
      ev.preventDefault();
      promptAddReadingHint();
    } else if (key === 'o') {
      ev.preventDefault();
      const card = appState.filteredCards[appState.cardIndex];
      if (card) jumpToCardPassage(card, 'smooth');
    } else if (key === 'p') {
      ev.preventDefault();
      el.pageInput.focus();
      el.pageInput.select();
    } else if (key === 'l') {
      ev.preventDefault();
      toggleSpotlight();
    } else if (key === 't') {
      ev.preventDefault();
      toggleTimer();
    } else if (key === 'r') {
      ev.preventDefault();
      nextReader();
    } else if (key === 'f') {
      ev.preventDefault();
      document.body.classList.toggle('zen-mode');
      showToast(document.body.classList.contains('zen-mode') ? 'Zen Mode ON (F to exit)' : 'Zen Mode OFF');
    } else if (key === 'b') {
      ev.preventDefault();
      document.body.classList.remove('zen-mode');
      document.body.classList.toggle('sidebar-collapsed');
    } else if (key === 'w') {
      ev.preventDefault();
      document.body.classList.remove('zen-mode', 'sidebar-collapsed');
      switchSidebarTab('words');
    } else if (key === 'c') {
      ev.preventDefault();
      document.body.classList.remove('zen-mode', 'sidebar-collapsed');
      switchSidebarTab('cards');
    } else if (key === 'q') {
      ev.preventDefault();
      document.body.classList.remove('zen-mode', 'sidebar-collapsed');
      switchSidebarTab('session');
    } else if (ev.key === '?') {
      ev.preventDefault();
      document.body.classList.remove('zen-mode', 'sidebar-collapsed');
      switchSidebarTab('session');
      el.noteQuickInput.focus();
      showToast('Pin a Question or Aha-Moment to this page');
    } else if (key === 'a') {
      ev.preventDefault();
      promptManualAddWord();
    } else if (key === 'g') {
      ev.preventDefault();
      window.location.href = el.headerFullDeckLink.href;
    } else if (key === 'v') {
      ev.preventDefault();
      window.location.href = el.sidebarVocabLink.href;
    } else if (key === 'x') {
      ev.preventDefault();
      document.body.classList.remove('zen-mode', 'sidebar-collapsed');
      switchSidebarTab('cards');
      flipMini();
    } else if (ev.key === '[') {
      ev.preventDefault();
      document.body.classList.remove('zen-mode', 'sidebar-collapsed');
      switchSidebarTab('cards');
      prevMini();
    } else if (ev.key === ']') {
      ev.preventDefault();
      document.body.classList.remove('zen-mode', 'sidebar-collapsed');
      switchSidebarTab('cards');
      nextMini();
    }
  });
}

// =========================================================================
// BOOT
// =========================================================================
async function boot() {
  bindEvents();
  updateTimerUI();
  try {
    const data = await apiJson('/api/tracks');
    appState.tracks = data.tracks || [];
    const saved = data.state || {};

    el.bookSelect.innerHTML = appState.tracks
      .map((t) => `<option value="${escapeHtml(t.slug)}">${escapeHtml(t.title)}${t.pdfAvailable ? '' : ' (No PDF)'}</option>`)
      .join('');

    if (Array.isArray(saved.readers)) {
      appState.readers = saved.readers;
      appState.activeReaderIdx = Number(saved.activeReaderIdx || 0);
      el.readersInput.value = appState.readers.join('\n');
    }
    if (saved.spotlightSpeed) {
      appState.spotlightSpeed = Math.max(1, Math.min(7, Number(saved.spotlightSpeed) || 2));
    }
    if (saved.bookmarks && typeof saved.bookmarks === 'object') {
      appState.privateBookmarks = saved.bookmarks;
    }
    if (saved.uiScale) {
      applyUiZoom(Number(saved.uiScale) || 1.0, false);
    }
    setHintLevel(saved.hintLevel || 'b1', false);
    setAutoHoverCoach(Boolean(saved.autoHoverCoach), false);
    renderReadersUI();
    updateSpotlightHudUI();
    applyPdfTheme(saved.pdfTheme || 'dark');

    const params = new URLSearchParams(window.location.search);
    const requestedBook = params.get('book');
    const requestedPage = Number(params.get('page') || 0);
    const requestedCardId = params.get('card');
    const defaultTrack =
      appState.tracks.find((t) => t.slug === requestedBook) ||
      appState.tracks.find((t) => t.slug === saved.book) ||
      appState.tracks.find((t) => t.status === 'active') ||
      appState.tracks[0];
    if (defaultTrack) {
      const bootState = { ...saved };
      if (requestedPage >= 1) {
        bootState.book = defaultTrack.slug;
        bootState.page = requestedPage;
      }
      await selectTrack(defaultTrack.slug, bootState);
      if (requestedCardId) {
        const linked = appState.allCards.find((c) => c.id === requestedCardId);
        if (linked) openCardInSidebar(linked, !requestedPage);
      }
    }
  } catch (err) {
    showToast(`Failed to load Cabin tracks: ${err.message}`);
  }
}

boot();
