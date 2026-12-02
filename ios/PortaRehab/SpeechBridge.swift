import AVFoundation
import WebKit

/// Spoken form-check cues for the iPhone app. The page posts {t, rate} to
/// window.webkit.messageHandlers.samSpeak (see say() in index.html) and the phone's own voice reads it.
/// Unlike the web page's voice, this also plays when the iPhone's silent switch is on, and lowers any
/// music that's playing while it speaks.
final class SpeechBridge: NSObject, WKScriptMessageHandler, AVSpeechSynthesizerDelegate {
  private let synth = AVSpeechSynthesizer()
  /// Used while the camera form check runs. Changing or switching off the app's audio session while
  /// the web view is capturing stops the camera (and the mic for form videos), which is why the camera
  /// sometimes cut out right as a cue was spoken. This synthesizer uses its own audio session that the
  /// system manages, so the app's session, and the camera with it, are left alone.
  private let camSynth: AVSpeechSynthesizer = {
    let s = AVSpeechSynthesizer()
    s.usesApplicationAudioSession = false
    return s
  }()
  /// True while the page says the camera is on ({cam: true/false} from FormRun in index.html).
  private var camOn = false
  private lazy var voice: AVSpeechSynthesisVoice? = {
    let lang = Locale.preferredLanguages.first ?? "en-US"
    let english = AVSpeechSynthesisVoice.speechVoices().filter { $0.language.hasPrefix("en") }
    // Prefer an enhanced or premium voice the person has downloaded, in their own English variant.
    let best = english.sorted { $0.quality.rawValue > $1.quality.rawValue }
    return best.first { $0.language == lang } ?? best.first { $0.language == "en-US" }
      ?? AVSpeechSynthesisVoice(language: "en-US")
  }()

  override init() {
    super.init()
    synth.delegate = self
  }

  func userContentController(
    _ userContentController: WKUserContentController, didReceive message: WKScriptMessage
  ) {
    guard let body = message.body as? [String: Any] else { return }
    if let cam = body["cam"] as? Bool {
      camOn = cam
      return
    }
    guard let text = body["t"] as? String, !text.isEmpty else { return }
    let rate = (body["rate"] as? NSNumber)?.floatValue ?? 1
    let u = AVSpeechUtterance(string: text)
    u.voice = voice
    u.rate = min(AVSpeechUtteranceMaximumSpeechRate, AVSpeechUtteranceDefaultSpeechRate * rate)
    synth.stopSpeaking(at: .immediate)
    camSynth.stopSpeaking(at: .immediate)
    if camOn {
      camSynth.speak(u)
      return
    }
    let session = AVAudioSession.sharedInstance()
    if session.category != .playAndRecord {
      try? session.setCategory(.playback, mode: .voicePrompt, options: [.duckOthers])
      try? session.setActive(true)
    }
    synth.speak(u)
  }

  func speechSynthesizer(_ synthesizer: AVSpeechSynthesizer, didFinish utterance: AVSpeechUtterance) {
    // Let other audio (music) come back to full volume.
    // While a form video records sound, the web view owns the mic session: leave it on.
    // camSynth runs on its own session, so there's nothing to switch off for it.
    if synthesizer === synth, !camOn, !synthesizer.isSpeaking,
      AVAudioSession.sharedInstance().category != .playAndRecord
    {
      try? AVAudioSession.sharedInstance().setActive(false, options: .notifyOthersOnDeactivation)
    }
  }
}
