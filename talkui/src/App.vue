<template>
  <div class="app-container">

    <!-- Language picker — shown only when no language selected -->
    <div v-if="!selectedLang" class="lang-picker">
      <div class="picker-title">Small Talk</div>
      <div class="picker-subtitle">Pick a language to practice</div>
      <div class="lang-grid">
        <button
          v-for="lang in LANGUAGES"
          :key="lang.code"
          class="lang-card"
          @click="selectLanguage(lang)"
        >
          <span class="lang-flag">{{ lang.flag }}</span>
          <span class="lang-name">{{ lang.name }}</span>
          <span class="lang-native">{{ lang.native }}</span>
        </button>
      </div>
    </div>

    <!-- Main app — shown once language is selected -->
    <template v-else>
      <div class="app-header">
        <button class="lang-switch-btn" @click="switchLanguage" title="Change language">
          <span>{{ selectedLang.flag }}</span>
          <span class="lang-switch-name">{{ selectedLang.name }}</span>
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="12" height="12">
            <polyline points="6 9 12 15 18 9"/>
          </svg>
        </button>

        <div class="header-actions">
          <button class="speed-toggle" @click="cycleSpeed">{{ playbackSpeed }}x</button>
          <button class="clear-btn" @click="clearSession" title="Clear Session">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <polyline points="3 6 5 6 21 6"></polyline>
              <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"></path>
              <line x1="10" y1="11" x2="10" y2="17"></line>
              <line x1="14" y1="11" x2="14" y2="17"></line>
            </svg>
          </button>
        </div>
      </div>

      <div class="chat-container" ref="chatContainerRef">
        <div
          v-for="(msg, i) in conversationHistory"
          :key="i"
          :class="['message-row', msg.role]"
        >
          <div class="bubble-wrapper">
            <div class="bubble">{{ msg.content }}</div>
            <div
              v-if="msg.translation"
              class="translation-block"
              :class="{ 'is-blurred': !msg.isRevealed }"
              @click="msg.isRevealed = !msg.isRevealed"
            >
              {{ msg.translation }}
              <span v-if="!msg.isRevealed" class="reveal-hint">Tap to translate</span>
            </div>
          </div>

          <button
            v-if="msg.role === 'assistant' && msg.audioUrl"
            @click="playAudio(msg.audioUrl)"
            class="replay-btn"
            title="Replay audio"
          >
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
              <path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"></path>
            </svg>
          </button>
        </div>
      </div>

      <div v-if="latestFeedback" class="feedback-card">
        <div class="feedback-header">Suggestions / Corrections</div>
        <p class="feedback-text">{{ latestFeedback }}</p>
      </div>

      <div class="controls-section">
        <div class="live-transcript" v-if="appState === 'Listening' && liveTranscript">
          {{ liveTranscript }}
        </div>
        <button
          class="mic-toggle-btn"
          :class="{ listening: appState === 'Listening' }"
          @click="toggleRecording"
          :disabled="appState === 'Thinking...' || appState === 'Speaking...'"
        >
          <svg v-if="appState === 'Idle'" class="icon-mic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="9" y="2" width="6" height="12" rx="3"></rect>
            <path d="M5 10v2a7 7 0 0 0 14 0v-2"></path>
            <line x1="12" y1="19" x2="12" y2="22"></line>
            <line x1="8" y1="22" x2="16" y2="22"></line>
          </svg>
          <svg v-else-if="appState === 'Listening'" class="icon-mic red" viewBox="0 0 24 24" fill="none" stroke="#dc3545" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="9" y="2" width="6" height="12" rx="3"></rect>
            <path d="M5 10v2a7 7 0 0 0 14 0v-2"></path>
            <line x1="12" y1="19" x2="12" y2="22"></line>
            <line x1="8" y1="22" x2="16" y2="22"></line>
          </svg>
          <svg v-else class="icon-spinner" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <line x1="12" y1="2" x2="12" y2="6"></line>
            <line x1="12" y1="18" x2="12" y2="22"></line>
            <line x1="4.93" y1="4.93" x2="7.76" y2="7.76"></line>
            <line x1="16.24" y1="16.24" x2="19.07" y2="19.07"></line>
            <line x1="2" y1="12" x2="6" y2="12"></line>
            <line x1="18" y1="12" x2="22" y2="12"></line>
            <line x1="4.93" y1="19.07" x2="7.76" y2="16.24"></line>
            <line x1="16.24" y1="4.93" x2="19.07" y2="7.76"></line>
          </svg>
        </button>
        <div class="status-text">{{ appState }}</div>
      </div>
    </template>

  </div>
</template>

<script setup>
import { ref, nextTick, watch, onMounted } from 'vue'
import axios from 'axios'
import { useVAD } from './useVAD.js'

const API_BASE = 'http://127.0.0.1:8000'

// ── Language definitions ─────────────────────────────────────────
const LANGUAGES = [
  {
    code:    'Japanese',
    sttCode: 'ja-JP',
    name:    'Japanese',
    native:  '日本語',
    flag:    '🇯🇵',
  },
  {
    code:    'French',
    sttCode: 'fr-FR',
    name:    'French',
    native:  'Français',
    flag:    '🇫🇷',
  },
  {
    code:    'Spanish',
    sttCode: 'es-ES',
    name:    'Spanish',
    native:  'Español',
    flag:    '🇪🇸',
  },
  {
    code:    'German',
    sttCode: 'de-DE',
    name:    'German',
    native:  'Deutsch',
    flag:    '🇩🇪',
  },
]

// ── State ────────────────────────────────────────────────────────
const selectedLang        = ref(null)   // full lang object or null
const appState            = ref('Idle')
const conversationHistory = ref([])
const apiHistory          = ref([])
const latestFeedback      = ref(null)
const liveTranscript      = ref('')
const chatContainerRef    = ref(null)
const playbackSpeed       = ref(1.0)
let   vad                 = null

// ── Persist history keyed per language ──────────────────────────
const historyKey    = (lang) => `conv_history_${lang.code}`
const apiHistoryKey = (lang) => `api_history_${lang.code}`

// ── On mount — restore last language if any ──────────────────────
onMounted(() => {
  const savedCode = localStorage.getItem('selected_lang')
  if (savedCode) {
    const lang = LANGUAGES.find(l => l.code === savedCode)
    if (lang) selectLanguage(lang, /* restore= */ true)
  }
})

// ── Select / switch language ─────────────────────────────────────
const selectLanguage = (lang, restore = false) => {
  selectedLang.value = lang
  localStorage.setItem('selected_lang', lang.code)

  // Load this language's saved history
  const savedConv = localStorage.getItem(historyKey(lang))
  const savedApi  = localStorage.getItem(apiHistoryKey(lang))
  conversationHistory.value = savedConv ? JSON.parse(savedConv) : []
  apiHistory.value          = savedApi  ? JSON.parse(savedApi)  : []
  latestFeedback.value      = null

  if (conversationHistory.value.length > 0) {
    scrollToBottom()
  } else {
    openingGreeting()
  }
}

const switchLanguage = () => {
  // Stop any ongoing audio/VAD
  vad?.stop()
  vad = null
  appState.value = 'Idle'
  selectedLang.value = null
}

// ── Persist per-language history ─────────────────────────────────
watch(conversationHistory, (val) => {
  if (selectedLang.value)
    localStorage.setItem(historyKey(selectedLang.value), JSON.stringify(val))
}, { deep: true })

watch(apiHistory, (val) => {
  if (selectedLang.value)
    localStorage.setItem(apiHistoryKey(selectedLang.value), JSON.stringify(val))
}, { deep: true })

// ── Opening greeting ─────────────────────────────────────────────
const openingGreeting = async () => {
  const lang = selectedLang.value
  appState.value = 'Thinking...'
  try {
    const { data: chatData } = await axios.post(`${API_BASE}/chat/`, {
      language: lang.code,
      history:  [],
      user_message: `[System: Start the conversation. Greet the user warmly in ${lang.name}. Introduce yourself briefly and ask what they feel like talking about today. 1-2 sentences max.]`,
    })

    apiHistory.value.push({ role: 'assistant', content: chatData.full_response })

    appState.value = 'Speaking...'
    const { data: audioData } = await axios.post(
      `${API_BASE}/speak/`,
      { text: chatData.reply, language: lang.code },
      { responseType: 'blob' }
    )

    const audioUrl = URL.createObjectURL(audioData)
    conversationHistory.value.push({
      role: 'assistant', content: chatData.reply,
      translation: chatData.translation, isRevealed: false, audioUrl,
    })
    scrollToBottom()

    const audio = new Audio(audioUrl)
    audio.playbackRate = playbackSpeed.value
    audio.onended = () => { appState.value = 'Idle' }
    audio.onerror = () => { appState.value = 'Idle' }
    audio.play()
  } catch (err) {
    console.error('Greeting error:', err)
    appState.value = 'Idle'
  }
}

// ── Clear session ────────────────────────────────────────────────
const clearSession = () => {
  if (confirm('Clear this conversation and start fresh?')) {
    conversationHistory.value = []
    apiHistory.value          = []
    latestFeedback.value      = null
    if (selectedLang.value) {
      localStorage.removeItem(historyKey(selectedLang.value))
      localStorage.removeItem(apiHistoryKey(selectedLang.value))
    }
    openingGreeting()
  }
}

// ── Speed ────────────────────────────────────────────────────────
const cycleSpeed = () => {
  if      (playbackSpeed.value === 1.0) playbackSpeed.value = 0.8
  else if (playbackSpeed.value === 0.8) playbackSpeed.value = 0.6
  else                                  playbackSpeed.value = 1.0
}

// ── VAD / recording ──────────────────────────────────────────────
const toggleRecording = () => {
  if (appState.value === 'Idle') {
    startVAD()
  } else if (appState.value === 'Listening') {
    const text = liveTranscript.value.trim()
    vad?.stop(); vad = null
    liveTranscript.value = ''
    appState.value = 'Idle'
    if (text) processTurn(text)
  }
}

const startVAD = async () => {
  liveTranscript.value = ''
  vad = useVAD({
    language:     selectedLang.value.sttCode,
    silenceDelay: 1500,
    onSpeechStart: () => {},
    onTranscript:  (text) => { liveTranscript.value = text },
    onSpeechEnd:   (finalText) => {
      liveTranscript.value = ''
      appState.value = 'Idle'
      vad = null
      processTurn(finalText)
    },
  })
  try {
    await vad.start()
    appState.value = 'Listening'
  } catch (err) {
    console.error('Mic error:', err)
    vad = null
    appState.value = 'Idle'
  }
}

// ── Core turn ────────────────────────────────────────────────────
const processTurn = async (userText) => {
  const lang = selectedLang.value
  appState.value = 'Thinking...'
  liveTranscript.value = ''

  conversationHistory.value.push({ role: 'user', content: userText })
  apiHistory.value.push({ role: 'user', content: userText })
  scrollToBottom()

  try {
    const { data: chatData } = await axios.post(`${API_BASE}/chat/`, {
      language:     lang.code,
      history:      apiHistory.value.slice(-10),
      user_message: userText,
    })

    apiHistory.value.push({ role: 'assistant', content: chatData.full_response })
    latestFeedback.value = chatData.feedback
    appState.value = 'Speaking...'

    const { data: audioData } = await axios.post(
      `${API_BASE}/speak/`,
      { text: chatData.reply, language: lang.code },
      { responseType: 'blob' }
    )

    const audioUrl = URL.createObjectURL(audioData)
    conversationHistory.value.push({
      role: 'assistant', content: chatData.reply,
      translation: chatData.translation, isRevealed: false, audioUrl,
    })
    scrollToBottom()

    const audio = new Audio(audioUrl)
    audio.playbackRate = playbackSpeed.value
    audio.onended = () => { appState.value = 'Idle' }
    audio.onerror = () => { appState.value = 'Idle' }
    audio.play()
  } catch (err) {
    console.error('Turn error:', err)
    appState.value = 'Idle'
  }
}

// ── Helpers ──────────────────────────────────────────────────────
const scrollToBottom = async () => {
  await nextTick()
  if (chatContainerRef.value)
    chatContainerRef.value.scrollTop = chatContainerRef.value.scrollHeight
}

const playAudio = (url) => {
  if (!url) return
  const audio = new Audio(url)
  audio.playbackRate = playbackSpeed.value
  audio.play()
}
</script>

<style scoped>
/* ── Base ── */
*, *::before, *::after { margin: 0; padding: 0; box-sizing: border-box; }

.app-container {
  max-width: 500px;
  margin: 0 auto;
  height: 90vh;
  display: flex;
  flex-direction: column;
  padding: 20px;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  color: #111;
  background-color: #fafafa;
}

/* ── Language picker ── */
.lang-picker {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  flex: 1;
  gap: 24px;
}

.picker-title {
  font-size: 22px;
  font-weight: 700;
  letter-spacing: 0.02em;
  color: #111;
}

.picker-subtitle {
  font-size: 13px;
  color: #888;
  margin-top: -16px;
}

.lang-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  width: 100%;
}

.lang-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  padding: 16px 10px;
  background: #fff;
  border: 1px solid #e0e0e0;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.15s;
}

.lang-card:hover {
  border-color: #333;
  background: #f5f5f5;
  transform: translateY(-1px);
}

.lang-flag  { font-size: 26px; }
.lang-name  { font-size: 13px; font-weight: 600; color: #111; }
.lang-native { font-size: 11px; color: #888; }

/* ── Header ── */
.app-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-bottom: 10px;
  border-bottom: 1px solid #eaeaea;
  margin-bottom: 15px;
}

.lang-switch-btn {
  display: flex;
  align-items: center;
  gap: 5px;
  background: #f0f0f0;
  border: 1px solid #ddd;
  border-radius: 20px;
  padding: 4px 10px;
  font-size: 13px;
  cursor: pointer;
  color: #333;
  transition: all 0.15s;
}

.lang-switch-btn:hover { background: #e4e4e4; }
.lang-switch-name { font-weight: 600; }

.header-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.clear-btn {
  background: transparent;
  border: none;
  cursor: pointer;
  color: #888;
  padding: 4px;
  display: flex;
  align-items: center;
  transition: color 0.2s;
}

.clear-btn:hover { color: #dc3545; }
.clear-btn svg { width: 18px; height: 18px; }

.speed-toggle {
  background: #f0f0f0;
  border: 1px solid #ddd;
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: bold;
  color: #555;
  cursor: pointer;
  transition: all 0.2s;
}

.speed-toggle:hover { background: #e4e4e4; color: #000; }

/* ── Chat ── */
.chat-container {
  flex-grow: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 15px;
  padding-right: 10px;
  margin-bottom: 10px;
  scrollbar-width: thin;
  scrollbar-color: #ccc transparent;
}

.chat-container::-webkit-scrollbar { width: 6px; }
.chat-container::-webkit-scrollbar-thumb { background-color: #ccc; border-radius: 3px; }

.message-row {
  display: flex;
  align-items: center;
  gap: 10px;
  max-width: 90%;
}

.message-row.user      { align-self: flex-end;   flex-direction: row-reverse; }
.message-row.assistant { align-self: flex-start; }

.bubble-wrapper {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.message-row.user      .bubble-wrapper { align-items: flex-end; }
.message-row.assistant .bubble-wrapper { align-items: flex-start; }

.bubble {
  padding: 12px 16px;
  font-size: 15px;
  line-height: 1.4;
  border-radius: 18px;
}

.user      .bubble { background: #fff; color: #000; border: 1px solid #ddd; border-bottom-right-radius: 4px; }
.assistant .bubble { background: #222; color: #fff; border-bottom-left-radius: 4px; }

/* ── Translation ── */
.translation-block {
  font-size: 13px;
  color: #666;
  padding: 0 10px;
  transition: all 0.3s ease;
  position: relative;
  cursor: pointer;
  user-select: none;
}

.translation-block.is-blurred {
  color: transparent;
  text-shadow: 0 0 8px rgba(0,0,0,0.4);
}

.reveal-hint {
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  color: #333;
  font-size: 11px;
  font-weight: bold;
  text-shadow: none;
  background: rgba(255,255,255,0.8);
  padding: 2px 6px;
  border-radius: 4px;
  opacity: 0.8;
}

/* ── Replay ── */
.replay-btn {
  background: none;
  border: none;
  cursor: pointer;
  color: #666;
  opacity: 0.5;
  transition: opacity 0.2s;
  padding: 5px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.replay-btn:hover { opacity: 1; color: #111; }
.replay-btn svg   { width: 20px; height: 20px; }

/* ── Feedback ── */
.feedback-card {
  background: #fff;
  padding: 15px;
  border: 1px solid #ddd;
  border-left: 4px solid #333;
  border-radius: 4px;
  margin-bottom: 20px;
  flex-shrink: 0;
}

.feedback-header {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #777;
  margin-bottom: 8px;
}

.feedback-text { margin: 0; font-size: 14px; line-height: 1.5; }

/* ── Controls ── */
.controls-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #eaeaea;
}

.live-transcript {
  text-align: center;
  font-style: italic;
  color: #777;
  line-height: 1.4;
  font-size: 14px;
  min-height: 48px;
  padding: 8px 12px;
  margin-bottom: 12px;
}

.mic-toggle-btn {
  width: 90px;
  height: 90px;
  border-radius: 50%;
  border: 2px solid #333;
  background-color: #fff;
  cursor: pointer;
  display: flex;
  justify-content: center;
  align-items: center;
  transition: all 0.2s ease;
  box-shadow: 0 4px 6px rgba(0,0,0,0.05);
}

.mic-toggle-btn:hover:not(:disabled) { background-color: #f0f0f0; }
.mic-toggle-btn.listening { border-color: #dc3545; background-color: #fff5f5; animation: pulse 1.5s infinite; }
.mic-toggle-btn:disabled  { opacity: 0.5; cursor: not-allowed; }

.icon-mic     { width: 40px; height: 40px; color: #333; }
.icon-mic.red { color: #dc3545; }
.icon-spinner { width: 40px; height: 40px; color: #888; animation: spin 1.5s linear infinite; }

@keyframes spin  { 100% { transform: rotate(360deg); } }
@keyframes pulse {
  0%   { box-shadow: 0 0 0 0   rgba(220,53,69,0.4); }
  70%  { box-shadow: 0 0 0 15px rgba(220,53,69,0);   }
  100% { box-shadow: 0 0 0 0   rgba(220,53,69,0);   }
}

.status-text {
  margin-top: 10px;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 1px;
  color: #666;
}
</style>
