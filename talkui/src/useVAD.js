// useVAD.js — Voice Activity Detection via Web Audio API

export function useVAD({
  onSpeechStart,   // called when user starts talking
  onSpeechEnd,     // called with final transcript when silence detected
  onTranscript,    // called with interim transcript as user speaks
  silenceDelay = 1500,   // ms of silence before cutting off
  language = 'ja-JP',
}) {
  let audioContext = null
  let analyser = null
  let microphone = null
  let stream = null
  let recognition = null
  let animFrameId = null
  let silenceTimer = null
  let isSpeaking = false
  let isActive = false
  let finalTranscript = ''

  // ── Start VAD ──────────────────────────────────────────────────
  const start = async () => {
    isActive = true
    finalTranscript = ''

    // 1. Get mic stream
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true })
    } catch (err) {
      isActive = false
      throw err  // bubble up to App.vue's catch
    }

    // 2. Set up Web Audio analyser to measure volume
    audioContext = new AudioContext()
    analyser = audioContext.createAnalyser()
    microphone = audioContext.createMediaStreamSource(stream)

    analyser.fftSize = 512
    analyser.smoothingTimeConstant = 0.3
    microphone.connect(analyser)

    // 3. Set up Speech Recognition for transcript
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition
    recognition = new SR()
    recognition.lang = language
    recognition.continuous = true
    recognition.interimResults = true

    recognition.onresult = (e) => {
      let interim = ''
      for (let i = e.resultIndex; i < e.results.length; i++) {
        if (e.results[i].isFinal) finalTranscript += e.results[i][0].transcript
        else interim += e.results[i][0].transcript
      }
      if (onTranscript) onTranscript(finalTranscript + interim)

      // Reset silence timer every time speech comes in
      resetSilenceTimer()
    }

    recognition.onerror = (e) => {
      if (e.error !== 'no-speech') console.error('STT error:', e.error)
    }

    // Keep recognition alive
    recognition.onend = () => {
      if (isActive) recognition.start()
    }

    recognition.start()

    // 4. Start volume polling loop
    pollVolume()
  }

  // ── Volume polling ─────────────────────────────────────────────
  const pollVolume = () => {
    if (!isActive) return

    const dataArray = new Uint8Array(analyser.fftSize)
    analyser.getByteTimeDomainData(dataArray)

    // RMS volume calculation
    let sum = 0
    for (let i = 0; i < dataArray.length; i++) {
      const val = (dataArray[i] - 128) / 128
      sum += val * val
    }
    const rms = Math.sqrt(sum / dataArray.length)

    const THRESHOLD = 0.02  // tweak this if it's too sensitive or not sensitive enough

    if (rms > THRESHOLD) {
      // Sound detected
      if (!isSpeaking) {
        isSpeaking = true
        if (onSpeechStart) onSpeechStart()
      }
      resetSilenceTimer()
    }

    animFrameId = requestAnimationFrame(pollVolume)
  }

  // ── Silence timer ──────────────────────────────────────────────
  const resetSilenceTimer = () => {
    clearTimeout(silenceTimer)
    if (!isSpeaking) return   // don't cut off if they haven't started yet

    silenceTimer = setTimeout(() => {
      // Silence detected — end the turn
      const text = finalTranscript.trim()
      stop()
      if (text && onSpeechEnd) onSpeechEnd(text)
    }, silenceDelay)
  }

  // ── Stop VAD ───────────────────────────────────────────────────
  const stop = () => {
    isActive = false
    isSpeaking = false
    clearTimeout(silenceTimer)
    cancelAnimationFrame(animFrameId)

    if (recognition) { recognition.onend = null; recognition.stop() }
    if (microphone) microphone.disconnect()
    if (audioContext) audioContext.close()
    if (stream) stream.getTracks().forEach(t => t.stop())

    recognition = null
    audioContext = null
    analyser = null
    microphone = null
    stream = null
  }

  return { start, stop }
}
