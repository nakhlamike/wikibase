import Foundation
import SwiftUI
import OSLog

private let logger = Logger(subsystem: "com.wikibase.ios", category: "ChatViewModel")

@Observable
final class ChatViewModel {
    var messages: [ChatMessage] = []
    var inputText = ""
    var selectedTier: QueryTier = .standard
    var isQuerying = false
    var errorMessage: String?
    var selectedSources: [QuerySource]?
    var showSourceSheet = false

    private var apiClient: APIClient?

    init() {
        messages.append(ChatMessage(
            role: .system,
            content: "Welcome to WikiBase. Ask a question about your knowledge base."
        ))
    }

    func configure(with apiClient: APIClient) {
        self.apiClient = apiClient
    }

    @MainActor
    func sendQuery() async {
        let text = inputText.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !text.isEmpty, !isQuerying else { return }

        inputText = ""
        errorMessage = nil

        let userMessage = ChatMessage(role: .user, content: text)
        messages.append(userMessage)

        let streamingMessage = ChatMessage(
            role: .assistant,
            content: "",
            isStreaming: true
        )
        messages.append(streamingMessage)
        isQuerying = true

        do {
            guard let apiClient else {
                throw APIError.invalidURL
            }

            let result = try await apiClient.query(text, tier: selectedTier)

            if let lastIndex = messages.indices.last {
                messages[lastIndex] = ChatMessage(
                    role: .assistant,
                    content: result.answer,
                    queryResult: result
                )
            }

            logger.info("Query completed: \(result.sources.count) sources")
        } catch {
            logger.error("Query failed: \(error.localizedDescription)")

            if let lastIndex = messages.indices.last {
                messages[lastIndex] = ChatMessage(
                    role: .assistant,
                    content: "Sorry, I encountered an error: \(error.localizedDescription)"
                )
            }
            errorMessage = error.localizedDescription
        }

        isQuerying = false
    }

    func showSources(for message: ChatMessage) {
        guard let sources = message.queryResult?.sources, !sources.isEmpty else { return }
        selectedSources = sources
        showSourceSheet = true
    }

    func clearChat() {
        messages.removeAll()
        messages.append(ChatMessage(
            role: .system,
            content: "Chat cleared. Ask a new question."
        ))
    }

    var canSend: Bool {
        !inputText.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty && !isQuerying
    }
}
