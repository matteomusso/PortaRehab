import Foundation
import LiteRTLM
import WebKit

/// Ask Sam's on-device model for the iPhone app.
///
/// The page talks to this through `window.webkit.messageHandlers.samNative` (see NATIVE in
/// index.html):
///   {op:'init'}                               -> replies {ok:true} once Gemma is loaded
///   {op:'ask', id, sys, hist, q, max, greedy} -> streams the answer to window.__samEvt(id, text, done, err)
///   {op:'cancel', id}                         -> stops that answer
/// The model is the same file the web site uses (Gemma 3 1B, int4, .litertlm), built into the app.
@MainActor
final class SamBridge: NSObject, WKScriptMessageHandlerWithReply {
  weak var webView: WKWebView?
  private var engine: Engine?
  private var starting: Task<String?, Never>?
  private var answers: [Int: Task<Void, Never>] = [:]
  private var conversations: [Int: Conversation] = [:]

  func userContentController(
    _ userContentController: WKUserContentController, didReceive message: WKScriptMessage,
    replyHandler: @escaping (Any?, String?) -> Void
  ) {
    guard let body = message.body as? [String: Any], let op = body["op"] as? String else {
      replyHandler(nil, "bad message")
      return
    }
    switch op {
    case "init":
      Task {
        if let err = await self.start() { replyHandler(["ok": false, "err": err], nil) }
        else { replyHandler(["ok": true], nil) }
      }
    case "ask":
      let id = (body["id"] as? NSNumber)?.intValue ?? 0
      ask(
        id: id, system: body["sys"] as? String ?? "", history: body["hist"] as? [[String: Any]] ?? [],
        question: body["q"] as? String ?? "", maxTokens: (body["max"] as? NSNumber)?.intValue ?? 300,
        greedy: body["greedy"] as? Bool ?? false)
      replyHandler(nil, nil)
    case "cancel":
      let id = (body["id"] as? NSNumber)?.intValue ?? 0
      try? conversations[id]?.cancel()
      answers[id]?.cancel()
      replyHandler(nil, nil)
    default:
      replyHandler(nil, "unknown op \(op)")
    }
  }

  /// Loads Gemma once. Tries the GPU (Metal) first, then the CPU. Returns an error message, or nil.
  private func start() async -> String? {
    if engine != nil { return nil }
    if let starting { return await starting.value }
    let task = Task { () -> String? in
      guard let model = Bundle.main.path(forResource: "gemma3-1b-it-int4", ofType: "litertlm") else {
        return "the model file is missing from the app"
      }
      let cache = FileManager.default.urls(for: .cachesDirectory, in: .userDomainMask)[0]
        .appendingPathComponent("litertlm", isDirectory: true)
      try? FileManager.default.createDirectory(at: cache, withIntermediateDirectories: true)
      var lastError = "unknown error"
      for backend in [Backend.gpu, Backend.cpu()] {
        do {
          let config = try EngineConfig(
            modelPath: model, backend: backend, maxNumTokens: 2048, cacheDir: cache.path)
          let e = Engine(engineConfig: config)
          try await e.initialize()
          self.engine = e
          NSLog("PortaRehab: Gemma started on \(backend.rawValue)")
          return nil
        } catch {
          lastError = "\(error)"
          NSLog("PortaRehab: Gemma failed on \(backend.rawValue): \(error)")
        }
      }
      return lastError
    }
    starting = task
    let err = await task.value
    if err != nil { starting = nil }
    return err
  }

  private func ask(
    id: Int, system: String, history: [[String: Any]], question: String, maxTokens: Int,
    greedy: Bool
  ) {
    answers[id] = Task {
      defer {
        self.conversations[id] = nil
        self.answers[id] = nil
      }
      guard let engine = self.engine else {
        self.send(id, "", done: true, error: "the model isn't ready")
        return
      }
      do {
        // Greedy decoding (top-k 1) matches the web app's settings for this model.
        let sampler =
          greedy
          ? try SamplerConfig(topK: 1, topP: 1, temperature: 1)
          : try SamplerConfig(topK: 40, topP: 0.95, temperature: 0.7)
        let earlier = history.compactMap { m -> Message? in
          guard let text = m["content"] as? String else { return nil }
          return Message(text, role: (m["role"] as? String) == "user" ? .user : .model)
        }
        let conversation = try await engine.createConversation(
          with: ConversationConfig(
            systemMessage: system.isEmpty ? nil : Message(system, role: .system),
            initialMessages: earlier, samplerConfig: sampler))
        self.conversations[id] = conversation
        for try await chunk in conversation.sendMessageStream(
          Message(question), maxOutputTokens: maxTokens)
        {
          if Task.isCancelled { break }
          let text = chunk.contents.compactMap { c -> String? in
            if case .text(let t) = c { return t }
            return nil
          }.joined()
          if !text.isEmpty { self.send(id, text, done: false, error: nil) }
        }
        self.send(id, "", done: true, error: nil)
      } catch {
        self.send(id, "", done: true, error: Task.isCancelled ? nil : "\(error)")
      }
    }
  }

  private func send(_ id: Int, _ text: String, done: Bool, error: String?) {
    let args: [Any] = [id, text, done, error ?? NSNull()]
    guard let data = try? JSONSerialization.data(withJSONObject: args),
      let json = String(data: data, encoding: .utf8)
    else { return }
    webView?.evaluateJavaScript("window.__samEvt&&window.__samEvt.apply(null,\(json))")
  }
}
