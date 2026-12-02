import SwiftUI
import UIKit
import WebKit

/// PortaRehab for iPhone: the same app as the web site (index.html and mp/, copied into the app's
/// "www" folder at build time), shown in a web view. The only native part is Ask Sam's model:
/// Gemma 3 1B runs with LiteRT-LM's Swift API (see SamBridge.swift), because Safari doesn't give a
/// web page enough memory to run it.
@main
struct PortaRehabApp: App {
  var body: some Scene {
    WindowGroup {
      AppWebView()
        .background(Color(uiColor: .systemBackground))
    }
  }
}

struct AppWebView: UIViewControllerRepresentable {
  func makeUIViewController(context: Context) -> WebViewController { WebViewController() }
  func updateUIViewController(_ vc: WebViewController, context: Context) {}
}

final class WebViewController: UIViewController, WKUIDelegate {
  static let scheme = "portarehab"
  private let files = BundleSchemeHandler()
  private let sam = SamBridge()
  private let speech = SpeechBridge()
  private var webView: WKWebView!

  override func viewDidLoad() {
    super.viewDidLoad()
    view.backgroundColor = .systemBackground

    let config = WKWebViewConfiguration()
    config.setURLSchemeHandler(files, forURLScheme: Self.scheme)
    config.userContentController.addScriptMessageHandler(sam, contentWorld: .page, name: "samNative")
    config.userContentController.add(speech, name: "samSpeak")
    config.allowsInlineMediaPlayback = true
    config.mediaTypesRequiringUserActionForPlayback = []

    webView = WKWebView(frame: view.bounds, configuration: config)
    webView.autoresizingMask = [.flexibleWidth, .flexibleHeight]
    webView.uiDelegate = self
    webView.isOpaque = false
    webView.backgroundColor = .systemBackground
    if #available(iOS 16.4, *) { webView.isInspectable = true }
    view.addSubview(webView)
    sam.webView = webView

    webView.load(URLRequest(url: URL(string: "\(Self.scheme)://localhost/index.html")!))
  }

  // The camera form check: the app already asked for camera access, so don't ask a second time.
  @available(iOS 15.0, *)
  func webView(
    _ webView: WKWebView, requestMediaCapturePermissionFor origin: WKSecurityOrigin,
    initiatedByFrame frame: WKFrameInfo, type: WKMediaCaptureType,
    decisionHandler: @escaping (WKPermissionDecision) -> Void
  ) {
    decisionHandler(.grant)
  }

  // Links that leave the app (for example to the web site) open in Safari.
  func webView(
    _ webView: WKWebView, createWebViewWith configuration: WKWebViewConfiguration,
    for navigationAction: WKNavigationAction, windowFeatures: WKWindowFeatures
  ) -> WKWebView? {
    if let url = navigationAction.request.url { UIApplication.shared.open(url) }
    return nil
  }
}

/// Serves the files in the app's "www" folder at portarehab://localhost/, so the page has a proper
/// origin (localStorage, IndexedDB, fetch of mp/ files and the camera all work as on the web site).
final class BundleSchemeHandler: NSObject, WKURLSchemeHandler {
  private let root = Bundle.main.resourceURL!.appendingPathComponent("www")
  private let types = [
    "html": "text/html; charset=utf-8", "js": "text/javascript", "mjs": "text/javascript",
    "css": "text/css", "json": "application/json", "wasm": "application/wasm",
    "txt": "text/plain; charset=utf-8", "png": "image/png", "jpg": "image/jpeg",
    "svg": "image/svg+xml", "mp4": "video/mp4", "task": "application/octet-stream",
  ]

  func webView(_ webView: WKWebView, start task: WKURLSchemeTask) {
    guard let url = task.request.url else { return }
    var path = url.path
    if path.isEmpty || path == "/" { path = "/index.html" }
    let file = root.appendingPathComponent(String(path.dropFirst())).standardizedFileURL
    guard file.path.hasPrefix(root.standardizedFileURL.path), let data = try? Data(contentsOf: file)
    else {
      let r = HTTPURLResponse(url: url, statusCode: 404, httpVersion: "HTTP/1.1", headerFields: [:])!
      task.didReceive(r)
      task.didFinish()
      return
    }
    let type = types[file.pathExtension.lowercased()] ?? "application/octet-stream"
    let r = HTTPURLResponse(
      url: url, statusCode: 200, httpVersion: "HTTP/1.1",
      headerFields: [
        "Content-Type": type, "Content-Length": String(data.count),
        "Access-Control-Allow-Origin": "*", "Cache-Control": "no-cache",
      ])!
    task.didReceive(r)
    task.didReceive(data)
    task.didFinish()
  }

  func webView(_ webView: WKWebView, stop task: WKURLSchemeTask) {}
}
