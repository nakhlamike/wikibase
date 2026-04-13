import Foundation

@Observable
@MainActor
final class WebSocketService {
    private var webSocketTask: URLSessionWebSocketTask?
    private let session = URLSession(configuration: .default)
    private var isConnected = false
    private var reconnectAttempts = 0
    private let maxReconnectAttempts = 5

    var onJobUpdate: ((JobUpdate) -> Void)?
    var onIngestProgress: ((IngestUpdate) -> Void)?
    var connectionState: ConnectionState = .disconnected

    enum ConnectionState: Sendable {
        case disconnected
        case connecting
        case connected
        case error(String)
    }

    func connect(baseURL: String, apiKey: String, tenantId: String) {
        disconnect()
        connectionState = .connecting

        let wsURL = baseURL
            .replacingOccurrences(of: "https://", with: "wss://")
            .replacingOccurrences(of: "http://", with: "ws://")

        guard let url = URL(string: "\(wsURL)/api/v1/tenants/\(tenantId)/ws?token=\(apiKey)") else {
            connectionState = .error("Invalid WebSocket URL")
            return
        }

        webSocketTask = session.webSocketTask(with: url)
        webSocketTask?.resume()
        isConnected = true
        connectionState = .connected
        reconnectAttempts = 0
        receiveMessages()
    }

    func disconnect() {
        webSocketTask?.cancel(with: .goingAway, reason: nil)
        webSocketTask = nil
        isConnected = false
        connectionState = .disconnected
    }

    private func receiveMessages() {
        webSocketTask?.receive { [weak self] result in
            Task { @MainActor in
                guard let self else { return }

                switch result {
                case .success(let message):
                    self.handleMessage(message)
                    self.receiveMessages()
                case .failure(let error):
                    self.connectionState = .error(error.localizedDescription)
                    self.isConnected = false
                    self.attemptReconnect()
                }
            }
        }
    }

    private func handleMessage(_ message: URLSessionWebSocketTask.Message) {
        let data: Data
        switch message {
        case .data(let d):
            data = d
        case .string(let s):
            guard let d = s.data(using: .utf8) else { return }
            data = d
        @unknown default:
            return
        }

        let decoder = JSONDecoder()
        decoder.keyDecodingStrategy = .convertFromSnakeCase

        if let jobUpdate = try? decoder.decode(JobUpdate.self, from: data) {
            onJobUpdate?(jobUpdate)
        } else if let ingestUpdate = try? decoder.decode(IngestUpdate.self, from: data) {
            onIngestProgress?(ingestUpdate)
        }
    }

    private func attemptReconnect() {
        guard reconnectAttempts < maxReconnectAttempts else {
            connectionState = .error("Max reconnection attempts reached")
            return
        }

        reconnectAttempts += 1
        let delay = Double(min(reconnectAttempts * 2, 30))

        Task { @MainActor in
            try? await Task.sleep(for: .seconds(delay))
            if !self.isConnected {
                self.connectionState = .connecting
                // Reconnection requires stored credentials - caller should re-invoke connect
            }
        }
    }

    func send(_ message: WebSocketMessage) {
        guard isConnected else { return }

        do {
            let data = try JSONEncoder().encode(message)
            let string = String(data: data, encoding: .utf8) ?? ""
            webSocketTask?.send(.string(string)) { error in
                if let error {
                    Task { @MainActor in
                        self.connectionState = .error(error.localizedDescription)
                    }
                }
            }
        } catch {
            connectionState = .error(error.localizedDescription)
        }
    }
}

// MARK: - WebSocket Message Types

struct JobUpdate: Codable, Sendable {
    let type: String // "job_update"
    let jobId: String
    let status: JobStatus
    let progress: Double
    let message: String?

    enum CodingKeys: String, CodingKey {
        case type
        case jobId = "job_id"
        case status, progress, message
    }
}

struct IngestUpdate: Codable, Sendable {
    let type: String // "ingest_progress"
    let documentId: String
    let step: String
    let progress: Double
    let details: String?

    enum CodingKeys: String, CodingKey {
        case type
        case documentId = "document_id"
        case step, progress, details
    }
}

struct WebSocketMessage: Codable, Sendable {
    let type: String
    let payload: [String: String]?
}
