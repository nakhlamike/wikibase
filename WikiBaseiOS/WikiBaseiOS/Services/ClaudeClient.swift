import Foundation
import OSLog

private let logger = Logger(subsystem: "com.wikibase.ios", category: "WikiServer")

/// Connects to the WikiBase server on your Mac.
/// Auto-discovers on local network, uses saved tunnel URL for remote.
@Observable
final class WikiServerClient {
    private let savedURLKey = "wikibase_server_url"
    private let defaultPort = 8888

    var serverURL: String {
        didSet { UserDefaults.standard.set(serverURL, forKey: savedURLKey) }
    }
    var isProcessing = false
    var isConnected = false
    var connectionMethod = "" // "local" or "tunnel"

    // Hardcoded tunnel URL — update when it changes
    private let hardcodedTunnel = "https://order-participants-angels-vote.trycloudflare.com"

    init() {
        self.serverURL = UserDefaults.standard.string(forKey: savedURLKey) ?? hardcodedTunnel
    }

    /// Try local network first, then saved tunnel URL.
    func autoConnect() async {
        // 1. Try common local IPs
        let localCandidates = getLocalCandidates()
        for candidate in localCandidates {
            if await tryConnect(candidate) {
                serverURL = candidate
                connectionMethod = "local"
                isConnected = true
                logger.info("Connected locally: \(candidate)")
                return
            }
        }

        // 2. Try saved tunnel URL
        if !serverURL.isEmpty {
            if await tryConnect(serverURL) {
                connectionMethod = "tunnel"
                isConnected = true
                logger.info("Connected via tunnel: \(self.serverURL)")
                return
            }
        }

        isConnected = false
        logger.warning("Could not connect to any server")
    }

    private func tryConnect(_ url: String) async -> Bool {
        guard let healthURL = URL(string: "\(url)/health") else { return false }
        var req = URLRequest(url: healthURL)
        req.timeoutInterval = 3
        do {
            let (data, response) = try await URLSession.shared.data(for: req)
            guard let http = response as? HTTPURLResponse, http.statusCode == 200 else { return false }
            if let json = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
               json["status"] as? String == "ok" {
                return true
            }
        } catch {}
        return false
    }

    private func getLocalCandidates() -> [String] {
        // Try to find the Mac on common local IPs
        var candidates: [String] = []

        // Get current WiFi gateway subnet
        if let ip = getWiFiAddress() {
            let parts = ip.split(separator: ".")
            if parts.count == 4 {
                let subnet = parts[0...2].joined(separator: ".")
                // Scan the subnet — try the most common IPs first
                for host in [40, 1, 2, 10, 20, 30, 50, 100, 101, 102, 103, 104, 105,
                             110, 150, 200, 25, 35, 42, 45, 55, 60, 75, 80, 90, 120, 130, 140, 160, 170, 180, 190, 210, 220, 250] {
                    candidates.append("http://\(subnet).\(host):\(defaultPort)")
                }
            }
        }

        // Always try these
        candidates.append("http://localhost:\(defaultPort)")
        candidates.append("http://127.0.0.1:\(defaultPort)")
        return candidates
    }

    private func getWiFiAddress() -> String? {
        var address: String?
        var ifaddr: UnsafeMutablePointer<ifaddrs>?
        guard getifaddrs(&ifaddr) == 0, let first = ifaddr else { return nil }
        defer { freeifaddrs(ifaddr) }

        for ptr in sequence(first: first, next: { $0.pointee.ifa_next }) {
            let flags = Int32(ptr.pointee.ifa_flags)
            let addr = ptr.pointee.ifa_addr.pointee

            if (flags & (IFF_UP | IFF_RUNNING)) != 0 && addr.sa_family == UInt8(AF_INET) {
                let name = String(cString: ptr.pointee.ifa_name)
                if name == "en0" { // WiFi interface
                    var hostname = [CChar](repeating: 0, count: Int(NI_MAXHOST))
                    getnameinfo(ptr.pointee.ifa_addr, socklen_t(addr.sa_len),
                                &hostname, socklen_t(hostname.count), nil, 0, NI_NUMERICHOST)
                    address = String(cString: hostname)
                }
            }
        }
        return address
    }

    // MARK: - API

    func query(_ question: String) async throws -> (answer: String, pagesConsulted: Int) {
        isProcessing = true
        defer { isProcessing = false }
        let body = try JSONSerialization.data(withJSONObject: ["question": question])
        let data = try await post("/query", body: body)
        guard let json = try JSONSerialization.jsonObject(with: data) as? [String: Any],
              let answer = json["answer"] as? String else { throw ServerError.parseError }
        return (answer, json["pages_consulted"] as? Int ?? 0)
    }

    func getPages() async throws -> [[String: Any]] {
        let data = try await get("/pages")
        guard let json = try JSONSerialization.jsonObject(with: data) as? [String: Any],
              let pages = json["pages"] as? [[String: Any]] else { return [] }
        return pages
    }

    func search(_ query: String) async throws -> [[String: Any]] {
        let q = query.addingPercentEncoding(withAllowedCharacters: .urlQueryAllowed) ?? query
        let data = try await get("/search?q=\(q)")
        guard let json = try JSONSerialization.jsonObject(with: data) as? [String: Any],
              let results = json["results"] as? [[String: Any]] else { return [] }
        return results
    }

    func ingest(text: String, filename: String) async throws -> Int {
        isProcessing = true
        defer { isProcessing = false }
        let body = try JSONSerialization.data(withJSONObject: ["text": text, "filename": filename])
        let data = try await post("/ingest", body: body)
        guard let json = try JSONSerialization.jsonObject(with: data) as? [String: Any] else { return 0 }
        return json["pages_created"] as? Int ?? 0
    }

    /// Send any file as base64 — server parses PDF, Word, Excel, images, etc.
    func ingestFile(data fileData: Data, filename: String) async throws -> Int {
        isProcessing = true
        defer { isProcessing = false }
        let b64 = fileData.base64EncodedString()
        let body = try JSONSerialization.data(withJSONObject: ["data": b64, "filename": filename])
        let responseData = try await post("/ingest-file", body: body)
        guard let json = try JSONSerialization.jsonObject(with: responseData) as? [String: Any] else { return 0 }
        return json["pages_created"] as? Int ?? 0
    }

    // MARK: - HTTP

    private func get(_ path: String) async throws -> Data {
        guard !serverURL.isEmpty, let url = URL(string: "\(serverURL)\(path)") else {
            throw ServerError.notConnected
        }
        var req = URLRequest(url: url)
        req.timeoutInterval = 120
        let (data, _) = try await URLSession.shared.data(for: req)
        return data
    }

    private func post(_ path: String, body: Data) async throws -> Data {
        guard !serverURL.isEmpty, let url = URL(string: "\(serverURL)\(path)") else {
            throw ServerError.notConnected
        }
        var req = URLRequest(url: url)
        req.httpMethod = "POST"
        req.setValue("application/json", forHTTPHeaderField: "Content-Type")
        req.httpBody = body
        req.timeoutInterval = 300
        let (data, _) = try await URLSession.shared.data(for: req)
        return data
    }
}

enum ServerError: LocalizedError {
    case invalidURL
    case parseError
    case notConnected

    var errorDescription: String? {
        switch self {
        case .invalidURL: "Invalid server URL"
        case .parseError: "Failed to parse response"
        case .notConnected: "Not connected to Mac server. Make sure the server is running."
        }
    }
}
